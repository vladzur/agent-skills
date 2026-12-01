#!/usr/bin/env python3
"""
Publica un review en un PR de GitHub a partir de un JSON de borrador.

Uso:
    post_review.py review.json --repo owner/repo --pr 123 [--dry-run]

Formato de review.json:
    {
      "event": "COMMENT" | "REQUEST_CHANGES" | "APPROVE",
      "body": "resumen en markdown",
      "comments": [
        {"path": "src/a.ts", "line": 42, "body": "..."},
        {"path": "src/a.ts", "start_line": 40, "line": 45, "body": "..."},
        {"path": "src/b.ts", "line": 7, "side": "LEFT", "body": "..."}
      ]
    }

Los comentarios cuya línea no forma parte del diff se mueven al cuerpo del
review para evitar el error 422 de GitHub.
"""

import argparse
import json
import re
import subprocess
import sys

HUNK_HEADER = re.compile(r"^@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@")
VALID_EVENTS = {"COMMENT", "REQUEST_CHANGES", "APPROVE"}


def gh_api(path, method="GET", payload=None, paginate=False):
    """
    Ejecuta `gh api` y devuelve la respuesta JSON decodificada.

    Con paginate=True concatena las páginas de un endpoint que devuelve listas.
    """
    cmd = ["gh", "api", "-X", method, path]
    if paginate:
        cmd.append("--paginate")
    if payload is not None:
        cmd += ["--input", "-"]
    result = subprocess.run(
        cmd,
        input=json.dumps(payload) if payload is not None else None,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        sys.exit(f"Error en gh api {method} {path}:\n{result.stderr or result.stdout}")
    if paginate:
        # --paginate concatena arreglos JSON como "][", se normaliza a uno solo
        return json.loads(re.sub(r"\]\s*\[", ",", result.stdout.strip() or "[]"))
    return json.loads(result.stdout) if result.stdout.strip() else {}


def parse_patch(patch):
    """
    Devuelve las líneas comentables de un patch unificado.

    Retorna dos diccionarios {numero_de_linea: id_de_hunk}, uno para RIGHT
    (versión nueva) y otro para LEFT (versión anterior).
    """
    right, left = {}, {}
    if not patch:
        return right, left
    hunk = -1
    old_line = new_line = 0
    for raw in patch.splitlines():
        header = HUNK_HEADER.match(raw)
        if header:
            hunk += 1
            old_line, new_line = int(header.group(1)), int(header.group(2))
            continue
        if hunk < 0 or raw.startswith("\\"):
            continue
        if raw.startswith("+"):
            right[new_line] = hunk
            new_line += 1
        elif raw.startswith("-"):
            left[old_line] = hunk
            old_line += 1
        else:
            right[new_line] = hunk
            left[old_line] = hunk
            old_line += 1
            new_line += 1
    return right, left


def validate_comment(comment, diff_lines):
    """
    Indica si un comentario puede publicarse inline; devuelve (ok, motivo).
    """
    path = comment.get("path")
    line = comment.get("line")
    side = comment.get("side", "RIGHT")
    if not path or not isinstance(line, int) or not comment.get("body"):
        return False, "faltan path, line o body"
    if path not in diff_lines:
        return False, "el archivo no está en el diff"
    lines = diff_lines[path][0 if side == "RIGHT" else 1]
    if line not in lines:
        return False, f"la línea {line} ({side}) no está en el diff"
    start = comment.get("start_line")
    if start is not None:
        start_side = comment.get("start_side", side)
        start_lines = diff_lines[path][0 if start_side == "RIGHT" else 1]
        if start not in start_lines or start_lines[start] != lines[line] or start >= line:
            return False, f"el rango {start}-{line} no está dentro de un mismo hunk"
    return True, ""


def build_payload(review, head_sha, diff_lines):
    """
    Arma el payload final y devuelve (payload, comentarios_movidos_al_cuerpo).
    """
    inline, moved = [], []
    for comment in review.get("comments", []):
        ok, reason = validate_comment(comment, diff_lines)
        if ok:
            item = {k: comment[k] for k in ("path", "line", "body") if k in comment}
            item["side"] = comment.get("side", "RIGHT")
            if "start_line" in comment:
                item["start_line"] = comment["start_line"]
                item["start_side"] = comment.get("start_side", item["side"])
            inline.append(item)
        else:
            moved.append((comment, reason))

    body = review.get("body", "").rstrip()
    if moved:
        body += "\n\n### Comentarios fuera del diff\n"
        for comment, _ in moved:
            location = f"{comment.get('path', '?')}:{comment.get('line', '?')}"
            body += f"\n**`{location}`**\n\n{comment.get('body', '')}\n"

    payload = {
        "commit_id": head_sha,
        "event": review.get("event", "COMMENT"),
        "body": body,
        "comments": inline,
    }
    return payload, moved


def main():
    parser = argparse.ArgumentParser(description="Publica un review de PR en GitHub.")
    parser.add_argument("review_file")
    parser.add_argument("--repo", required=True, help="owner/repo")
    parser.add_argument("--pr", required=True, type=int)
    parser.add_argument("--dry-run", action="store_true", help="valida y muestra el payload sin publicar")
    args = parser.parse_args()

    with open(args.review_file, encoding="utf-8") as fh:
        review = json.load(fh)

    event = review.get("event", "COMMENT").upper()
    if event not in VALID_EVENTS:
        sys.exit(f"event inválido: {event}. Usa uno de {sorted(VALID_EVENTS)}")
    review["event"] = event

    pr = gh_api(f"repos/{args.repo}/pulls/{args.pr}")
    head_sha = pr["head"]["sha"]
    author = pr["user"]["login"]
    viewer = gh_api("user")["login"]

    if event != "COMMENT" and author == viewer:
        print(f"Aviso: el PR es de {viewer}; GitHub no permite {event} en un PR propio. Se publica como COMMENT.")
        review["event"] = "COMMENT"

    files = gh_api(f"repos/{args.repo}/pulls/{args.pr}/files?per_page=100", paginate=True)
    diff_lines = {f["filename"]: parse_patch(f.get("patch")) for f in files}

    payload, moved = build_payload(review, head_sha, diff_lines)

    print(f"PR: {pr['html_url']} (head {head_sha[:8]})")
    print(f"Evento: {payload['event']}")
    print(f"Comentarios inline: {len(payload['comments'])}")
    print(f"Movidos al cuerpo: {len(moved)}")
    for comment, reason in moved:
        print(f"  - {comment.get('path')}:{comment.get('line')} -> {reason}")

    if args.dry_run:
        print("\n--- payload (dry-run, no se publicó) ---")
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return

    result = gh_api(f"repos/{args.repo}/pulls/{args.pr}/reviews", method="POST", payload=payload)
    print(f"\nReview publicado: {result.get('html_url', '(sin URL)')}")


if __name__ == "__main__":
    main()

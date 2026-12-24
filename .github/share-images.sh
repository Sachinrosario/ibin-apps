#!/bin/bash
# An app whose web/img/SHARED_FROM names another app reuses that app's picture folders
# (photos, host, life, season) instead of keeping a second copy in the repository.
set -e
for f in apps/*/web/img/SHARED_FROM; do
  [ -f "$f" ] || continue
  dst=$(dirname "$f"); src="apps/$(tr -d '[:space:]' < "$f")/web/img"
  for d in photos host life season; do [ -d "$src/$d" ] && [ ! -e "$dst/$d" ] && cp -r "$src/$d" "$dst/$d"; done
  echo "shared pictures: $src -> $dst"
done
# An app whose web/img/SHARED_MEDIA_FROM names another app reuses that app's numbered pictures (img/<n>.webp, img/t/) and audio/
# in its desktop and offline builds. The web page keeps one copy only (the app falls back to the other app's folder), so the
# web publishing step sets SKIP_MEDIA_SHARE=1.
if [ -z "$SKIP_MEDIA_SHARE" ]; then
  for f in apps/*/web/img/SHARED_MEDIA_FROM; do
    [ -f "$f" ] || continue
    dst=$(dirname "$(dirname "$f")"); src="apps/$(tr -d '[:space:]' < "$f")/web"
    cp -n "$src"/img/*.webp "$dst/img/" 2>/dev/null || true
    [ -d "$src/img/t" ] && cp -rn "$src/img/t" "$dst/img/"
    [ -d "$src/audio" ] && cp -rn "$src/audio" "$dst/"
    # Andaman Mapping: one picture per species (img/s) and flier pictures (img/f)
    for d in s f; do [ -d "$src/img/$d" ] && mkdir -p "$dst/img/$d" && cp -rn "$src/img/$d/." "$dst/img/$d/"; done
    echo "shared media: $src -> $dst"
  done
fi
# An app whose web/img/SHARED_PHOTOS_FROM names another app reuses that app's img/photos folder in its desktop and offline
# builds; the web page reads them from the other app's folder (no second copy on the site).
if [ -z "$SKIP_MEDIA_SHARE" ]; then
  for f in apps/*/web/img/SHARED_PHOTOS_FROM; do
    [ -f "$f" ] || continue
    dst=$(dirname "$f"); src="apps/$(tr -d '[:space:]' < "$f")/web/img"
    [ -d "$src/photos" ] && [ ! -e "$dst/photos" ] && cp -r "$src/photos" "$dst/photos"
    echo "shared photos: $src -> $dst"
  done
fi
# An app whose web/data/SHARED_DATA_FROM names another app reuses that app's per-plant record folders (data/d, data/g)
# in its desktop and offline builds; the web page reads them from the other app's folder.
if [ -z "$SKIP_MEDIA_SHARE" ]; then
  for f in apps/*/web/data/SHARED_DATA_FROM; do
    [ -f "$f" ] || continue
    dst=$(dirname "$f"); src="apps/$(tr -d '[:space:]' < "$f")/web/data"
    for d in d g; do [ -d "$src/$d" ] && [ ! -e "$dst/$d" ] && cp -r "$src/$d" "$dst/$d"; done
    echo "shared data: $src -> $dst"
  done
fi
# An app whose web/SHARED_FOLDERS lists "<folder of another app> <folder here>" lines (a tab between them when names have spaces) reuses those folders in its desktop and
# offline builds (Sasya Sampada uses Jeeva Sampada's pictures and web pages); its web page reads them from the other app's web copy.
if [ -z "$SKIP_MEDIA_SHARE" ]; then
  for f in apps/*/web/SHARED_FOLDERS; do
    [ -f "$f" ] || continue
    dst=$(dirname "$f")
    # "from<TAB>to" when a folder name has spaces, otherwise "from to"
    while IFS= read -r line || [ -n "$line" ]; do
      case "$line" in *"	"*) a=${line%%"	"*}; b=${line#*"	"} ;; *) a=${line%% *}; b=${line#* } ;; esac
      [ -n "$a" ] || continue
      [ -d "apps/$a" ] && [ ! -e "$dst/$b" ] && cp -r "apps/$a" "$dst/$b" && echo "shared folder: apps/$a -> $dst/$b"
    done < "$f"
  done
fi

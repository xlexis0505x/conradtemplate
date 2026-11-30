#!/usr/bin/env python3
"""Build optimized static _site artifact for GitHub Pages or Cloudflare Pages."""

import argparse
import os
import re
import shutil
import sys


EXCLUDED_DIRS = {
    "air",
    "arsenal",
    "land",
    "lattice",
    "news",
    "sea",
    "space",
    "subterranean",
    "infographic-fallback",
    "__pycache__",
}

ALLOWED_ROOT_JSON = {
    "index.json",
    "cn.json",
    "technology.json",
    "business.json",
    "about.json",
    "404.json",
    "400.json",
}

UNUSED_LIB_FILES = {
    "sanity.BzxcjWhO.esm.js",
    "algolia.RtFWnwuB.esm.js",
    "three.min.js",
}


def collect_active_external_assets(src: str):
    active_videos = set()
    active_images = set()

    for j in ["index.json", "cn.json", "about.json", "business.json", "technology.json"]:
        jp = os.path.join(src, j)
        if os.path.exists(jp):
            with open(jp, "r", encoding="utf-8") as f:
                content = f.read()
            for m in re.finditer(r"file-([a-f0-9]+)-mp4", content):
                active_videos.add(m.group(1) + ".mp4")
            for m in re.finditer(r"image-([a-f0-9]+-[0-9]+x[0-9]+)-([a-z]+)", content):
                active_images.add(f"{m.group(1)}.{m.group(2)}")

    for root, _, files in os.walk(os.path.join(src, "js")):
        for file in files:
            if file.endswith(".js"):
                with open(os.path.join(root, file), "r", encoding="utf-8") as f:
                    content = f.read()
                for m in re.finditer(r"([a-f0-9]{40}-[0-9]+x[0-9]+\.(?:png|jpg|jpeg|webp))", content):
                    active_images.add(m.group(1))

    with open(os.path.join(src, "index.html"), "r", encoding="utf-8") as f:
        content = f.read()
    for m in re.finditer(r"([a-f0-9]{40}-[0-9]+x[0-9]+\.(?:png|jpg|jpeg|webp))", content):
        active_images.add(m.group(1))

    return active_videos, active_images


def reencode_webp_in_place(directory: str, max_width: int, quality: int):
    if not os.path.exists(directory):
        return 0, 0
    from PIL import Image

    before_total = 0
    after_total = 0
    for fname in os.listdir(directory):
        if not fname.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
            continue
        fpath = os.path.join(directory, fname)
        if not os.path.isfile(fpath):
            continue
        orig_size = os.path.getsize(fpath)
        before_total += orig_size
        tmp_out = fpath + ".tmp.webp"
        try:
            with Image.open(fpath) as im:
                if im.width > max_width:
                    new_h = max(1, round(im.height * (max_width / im.width)))
                    im = im.resize((max_width, new_h), Image.Resampling.LANCZOS)
                has_alpha = im.mode in ("RGBA", "LA") or (
                    im.mode == "P" and "transparency" in im.info
                )
                im = im.convert("RGBA" if has_alpha else "RGB")
                im.save(tmp_out, "WEBP", quality=quality, method=4)
            if os.path.exists(tmp_out) and os.path.getsize(tmp_out) < orig_size:
                os.replace(tmp_out, fpath)
            elif os.path.exists(tmp_out):
                os.remove(tmp_out)
        except Exception as exc:
            print(f"Warning: failed to optimize {fpath}: {exc}", file=sys.stderr)
            if os.path.exists(tmp_out):
                os.remove(tmp_out)
        after_total += os.path.getsize(fpath)
    return before_total, after_total


def write_cloudflare_headers(dest: str):
    headers_content = """/assets/*
  Cache-Control: public, max-age=31536000, immutable

/_external/*
  Cache-Control: public, max-age=31536000, immutable

/models/*
  Cache-Control: public, max-age=31536000, immutable

/draco/*
  Cache-Control: public, max-age=31536000, immutable

/data/*
  Cache-Control: public, max-age=86400

/js/*
  Cache-Control: public, max-age=3600

/css/*
  Cache-Control: public, max-age=3600

/*.html
  Cache-Control: public, max-age=300
"""
    with open(os.path.join(dest, "_headers"), "w", encoding="utf-8") as f:
        f.write(headers_content)


def build_site(src: str, dest: str, base_href: str, max_image_kb: int):
    if os.path.exists(dest):
        shutil.rmtree(dest)
    os.makedirs(dest, exist_ok=True)

    active_videos, active_images = collect_active_external_assets(src)

    for item in os.listdir(src):
        if item in EXCLUDED_DIRS:
            continue
        if item.endswith(".json") and item not in ALLOWED_ROOT_JSON:
            continue
        if item.endswith((".py", ".md", ".orig")):
            continue

        s = os.path.join(src, item)
        d = os.path.join(dest, item)
        if os.path.isdir(s):
            if item == "_external":
                def filter_external(dir_path, filenames):
                    ignored = set()
                    if "files" in dir_path:
                        for f in filenames:
                            if f.endswith(".mp4") and f not in active_videos:
                                ignored.add(f)
                    if dir_path.endswith("production"):
                        for f in filenames:
                            if f not in active_images:
                                ignored.add(f)
                    return ignored

                shutil.copytree(s, d, symlinks=True, ignore=filter_external)
            elif item == "assets":
                def filter_assets(dir_path, filenames):
                    ignored = set()
                    if dir_path.endswith(os.path.join("assets", "js", "lib")):
                        for f in filenames:
                            if f in UNUSED_LIB_FILES:
                                ignored.add(f)
                    if dir_path.endswith(os.path.join("assets", "images", "products", "diveld")):
                        for f in filenames:
                            if f == "diveld_set1_normalobj.xxwlnabHlL.png":
                                ignored.add(f)
                    return ignored

                shutil.copytree(s, d, symlinks=True, ignore=filter_assets)
            else:
                shutil.copytree(s, d, symlinks=True)
        else:
            shutil.copy2(s, d)

    # Re-encode oversized images to WebP under existing filenames (Approach A)
    b1, a1 = reencode_webp_in_place(
        os.path.join(dest, "_external", "cdn.sanity.io", "images", "61nocsj5", "production"),
        max_width=1600,
        quality=78,
    )
    b2, a2 = reencode_webp_in_place(
        os.path.join(dest, "assets", "images", "subsea"),
        max_width=1200,
        quality=78,
    )
    b3, a3 = reencode_webp_in_place(
        os.path.join(dest, "assets", "images", "brand"),
        max_width=512,
        quality=82,
    )
    print(
        f"Image optimization: {(b1+b2+b3)/1e6:.2f} MB -> {(a1+a2+a3)/1e6:.2f} MB"
    )

    # Ensure .nojekyll is present so GitHub Pages serves _external without filtering
    with open(os.path.join(dest, ".nojekyll"), "w", encoding="utf-8") as f:
        f.write("")

    write_cloudflare_headers(dest)

    # Bake base href
    if not base_href.startswith("/"):
        base_href = "/" + base_href
    if not base_href.endswith("/"):
        base_href = base_href + "/"

    with open(os.path.join(dest, "index.html"), "r", encoding="utf-8") as f:
        html = f.read()
    html = html.replace('<base href="/"', f'<base href="{base_href}"')
    with open(os.path.join(dest, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)

    shutil.copy2(os.path.join(dest, "index.html"), os.path.join(dest, "404.html"))

    for route in ["technology", "business", "about"]:
        rdir = os.path.join(dest, route)
        os.makedirs(rdir, exist_ok=True)
        shutil.copy2(os.path.join(dest, "index.html"), os.path.join(rdir, "index.html"))

    # Create China round version in cn/ directory
    cn_dir = os.path.join(dest, "cn")
    os.makedirs(cn_dir, exist_ok=True)

    cn_html = html.replace("<head>", '<head><script>window.CONRAD_EDITION="china";</script>', 1)
    with open(os.path.join(cn_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(cn_html)

    shutil.copy2(os.path.join(cn_dir, "index.html"), os.path.join(cn_dir, "404.html"))

    for route in ["technology", "business", "about"]:
        rdir = os.path.join(cn_dir, route)
        os.makedirs(rdir, exist_ok=True)
        shutil.copy2(os.path.join(cn_dir, "index.html"), os.path.join(rdir, "index.html"))

    for jf in ["index.json", "technology.json", "business.json", "about.json"]:
        jpath = os.path.join(dest, jf)
        if os.path.exists(jpath):
            shutil.copy2(jpath, os.path.join(cn_dir, jf))

    if os.path.exists(os.path.join(dest, "index.json")):
        shutil.copy2(os.path.join(dest, "index.json"), os.path.join(dest, "cn.json"))

    # Budget check on optimized image directories
    oversized = []
    for check_dir in [
        os.path.join(dest, "_external"),
        os.path.join(dest, "assets", "images", "subsea"),
        os.path.join(dest, "assets", "images", "brand"),
    ]:
        if not os.path.exists(check_dir):
            continue
        for root, _, files in os.walk(check_dir):
            for fn in files:
                fp = os.path.join(root, fn)
                sz = os.path.getsize(fp)
                if sz > max_image_kb * 1024:
                    oversized.append((sz, fp))

    if oversized:
        for sz, fp in oversized:
            print(f"ERROR: image exceeds {max_image_kb}KB: {sz/1024:.1f}KB {fp}", file=sys.stderr)
        sys.exit(1)

    total_bytes = sum(
        os.path.getsize(os.path.join(r, fn))
        for r, _, fs in os.walk(dest)
        for fn in fs
    )
    print(f"Built {dest} successfully (total {total_bytes/1e6:.2f} MB, base={base_href}).")


def main():
    parser = argparse.ArgumentParser(description="Build Conrad static site artifact.")
    parser.add_argument("--src", default="conrad.prototype", help="Source directory")
    parser.add_argument("--out", default="_site", help="Output directory")
    parser.add_argument("--base", default="/conradtemplate/", help="Base href")
    parser.add_argument("--max-image-kb", type=int, default=500, help="Max optimized image size in KB")
    args = parser.parse_args()
    build_site(args.src, args.out, args.base, args.max_image_kb)


if __name__ == "__main__":
    main()

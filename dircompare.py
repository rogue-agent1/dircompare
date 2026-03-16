#!/usr/bin/env python3
"""dircompare - Compare two directory trees."""
import os, argparse, hashlib, sys

def scan_dir(path, exclude=None):
    exclude = exclude or {'.git', '__pycache__', 'node_modules', '.DS_Store'}
    files = {}
    for root, dirs, fnames in os.walk(path):
        dirs[:] = [d for d in dirs if d not in exclude]
        for f in fnames:
            if f in exclude: continue
            fp = os.path.join(root, f)
            rel = os.path.relpath(fp, path)
            try:
                stat = os.stat(fp)
                files[rel] = {'size': stat.st_size, 'mtime': stat.st_mtime}
            except OSError: pass
    return files

def file_hash(path):
    h = hashlib.md5()
    try:
        with open(path, 'rb') as f:
            for chunk in iter(lambda: f.read(65536), b''):
                h.update(chunk)
        return h.hexdigest()
    except: return None

def fmt(b):
    for u in ['B','KB','MB','GB']:
        if b < 1024: return f"{b:.1f}{u}"
        b /= 1024

def main():
    p = argparse.ArgumentParser(description='Compare directory trees')
    p.add_argument('dir1')
    p.add_argument('dir2')
    p.add_argument('--content', action='store_true', help='Compare file contents (slower)')
    p.add_argument('--summary', action='store_true', help='Summary only')
    args = p.parse_args()

    a = scan_dir(args.dir1)
    b = scan_dir(args.dir2)

    only_a = set(a) - set(b)
    only_b = set(b) - set(a)
    common = set(a) & set(b)
    
    different = []
    identical = 0
    for f in sorted(common):
        if a[f]['size'] != b[f]['size']:
            different.append(f)
        elif args.content:
            h1 = file_hash(os.path.join(args.dir1, f))
            h2 = file_hash(os.path.join(args.dir2, f))
            if h1 != h2: different.append(f)
            else: identical += 1
        else:
            identical += 1

    if not args.summary:
        if only_a:
            print(f"\nOnly in {args.dir1}: ({len(only_a)})")
            for f in sorted(only_a)[:30]:
                print(f"  - {f} ({fmt(a[f]['size'])})")
            if len(only_a) > 30: print(f"  ... +{len(only_a)-30} more")
        
        if only_b:
            print(f"\nOnly in {args.dir2}: ({len(only_b)})")
            for f in sorted(only_b)[:30]:
                print(f"  + {f} ({fmt(b[f]['size'])})")
            if len(only_b) > 30: print(f"  ... +{len(only_b)-30} more")
        
        if different:
            print(f"\nDifferent: ({len(different)})")
            for f in sorted(different)[:30]:
                print(f"  ~ {f} ({fmt(a[f]['size'])} vs {fmt(b[f]['size'])})")

    print(f"\n  {args.dir1}: {len(a)} files")
    print(f"  {args.dir2}: {len(b)} files")
    print(f"  Only left:  {len(only_a)}")
    print(f"  Only right: {len(only_b)}")
    print(f"  Different:  {len(different)}")
    print(f"  Identical:  {identical}")

if __name__ == '__main__':
    main()

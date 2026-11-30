#!/usr/bin/env python3
"""
EthOS Localization Release Inspector (Phase 3.4)

Provides CLI inspection of active distribution manifests, bundle checksums,
translation coverage, and release history across environments.
"""

import os
import sys
import json
import argparse

WORKSPACE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
STORE_DIR = os.path.join(WORKSPACE_DIR, "translation-store")
RELEASES_DIR = os.path.join(STORE_DIR, "releases")

ENVIRONMENTS = ["development", "staging", "production"]

def cmd_status(args):
    print("=" * 80)
    print("EthOS Active Localization Distribution Status")
    print("=" * 80)
    
    for env in ENVIRONMENTS:
        manifest_path = os.path.join(RELEASES_DIR, env, "manifest.json")
        print(f"\n[Environment: {env.upper()}]")
        if not os.path.exists(manifest_path):
            print("  No manifest found (uninitialized).")
            continue
            
        with open(manifest_path, "r", encoding="utf-8") as f:
            manifest = json.load(f)
            
        print(f"  Schema: {manifest.get('schema_version')} | Updated: {manifest.get('updated_at')} | Default: {manifest.get('default_locale')}")
        locales = manifest.get("locales", {})
        if not locales:
            print("  No active locales configured.")
            continue
            
        print(f"  {'Locale':<8} {'Version':<10} {'Status':<12} {'Coverage':<12} {'Approved':<10} {'Checksum':<18}")
        print(f"  {'-'*8} {'-'*10} {'-'*12} {'-'*12} {'-'*10} {'-'*18}")
        for loc, data in sorted(locales.items()):
            cov = f"{data.get('coverage_percent', 0.0)}%"
            approved = f"{data.get('approved_keys_count', 0)}/{data.get('total_catalog_keys', 509)}"
            chk = data.get("checksum", "")[:16] + "..."
            print(f"  {loc:<8} {data.get('version', '-'):<10} {data.get('status', '-'):<12} {cov:<12} {approved:<10} {chk:<18}")

def cmd_preview(args):
    manifest_path = os.path.join(RELEASES_DIR, args.environment, "manifest.json")
    if not os.path.exists(manifest_path):
        print(f"No manifest found for environment '{args.environment}' at {manifest_path}")
        return
    with open(manifest_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    print(json.dumps(data, indent=2))

def cmd_history(args):
    history_path = os.path.join(RELEASES_DIR, "history.json")
    print("=" * 90)
    print("EthOS Localization Release & Rollback Ledger")
    print("=" * 90)
    if not os.path.exists(history_path):
        print("No release history recorded yet.")
        return
        
    with open(history_path, "r", encoding="utf-8") as f:
        history = json.load(f)
        
    if not history:
        print("Release history is empty.")
        return
        
    print(f"{'Timestamp':<22} {'Event':<12} {'Env':<14} {'Locale':<8} {'Version':<10} {'Actor':<16} {'Notes'}")
    print(f"{'-'*22} {'-'*12} {'-'*14} {'-'*8} {'-'*10} {'-'*16} {'-'*20}")
    for item in history:
        evt = item.get("event_type", "RELEASE")
        ts = item.get("published_at") or item.get("timestamp", "-")
        env = item.get("environment", "-")
        loc = item.get("locale", "-")
        ver = item.get("version") or item.get("active_version", "-")
        actor = item.get("publisher", {}).get("id") if isinstance(item.get("publisher"), dict) else item.get("actor", "-")
        notes = item.get("reason") or (f"cov: {item.get('coverage', {}).get('coverage_percent', 0.0)}%" if 'coverage' in item else "")
        print(f"{ts:<22} {evt:<12} {env:<14} {loc:<8} {ver:<10} {actor:<16} {notes}")

def main():
    parser = argparse.ArgumentParser(description="EthOS Release Inspector")
    subparsers = parser.add_subparsers(dest="command")
    
    subparsers.add_parser("status", help="Display active localization status across environments")
    
    p_prev = subparsers.add_parser("preview", help="Preview environment manifest JSON")
    p_prev.add_argument("--environment", default="development", choices=ENVIRONMENTS)
    
    subparsers.add_parser("history", help="Display chronological release & rollback history")
    
    args = parser.parse_args()
    if args.command == "status":
        cmd_status(args)
    elif args.command == "preview":
        cmd_preview(args)
    elif args.command == "history":
        cmd_history(args)
    else:
        cmd_status(args)

if __name__ == "__main__":
    main()

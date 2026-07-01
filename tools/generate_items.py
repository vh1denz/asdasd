#!/usr/bin/env python3
"""Generate Minecraft item definition JSON files from a compact config.

All 56 item definitions in assets/minecraft/items/ follow the same pattern:
  - Check if the item has a custom_name component
  - If yes, select a model variant based on the custom name
  - If no match or no custom name, use the default base model

Instead of maintaining 56 nearly-identical JSON files (totaling ~3700 lines),
this script generates them from a single items_config.json (~1200 lines) that
contains only the unique data: the base model path and the list of name/model
variant mappings for each item.

Usage:
    python3 tools/generate_items.py

Reads:  tools/items_config.json
Writes: pack/assets/minecraft/items/*.json
"""

import json
import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(SCRIPT_DIR)
CONFIG_PATH = os.path.join(SCRIPT_DIR, "items_config.json")
OUTPUT_DIR = os.path.join(ROOT_DIR, "pack", "assets", "minecraft", "items")


def build_simple_model_ref(model_path):
    return {"type": "model", "model": model_path}


def build_case(variant):
    case = {"when": variant["when"]}
    if "model" in variant:
        case["model"] = build_simple_model_ref(variant["model"])
    elif "model_complex" in variant:
        case["model"] = variant["model_complex"]
    return case


def build_item_json(item_config):
    base = item_config["base"]
    fallback = item_config.get("fallback", base)
    variants = item_config["variants"]

    cases = [build_case(v) for v in variants]

    return {
        "model": {
            "type": "condition",
            "property": "has_component",
            "component": "custom_name",
            "on_true": {
                "type": "select",
                "property": "component",
                "component": "custom_name",
                "cases": cases,
                "fallback": build_simple_model_ref(fallback),
            },
            "on_false": build_simple_model_ref(base),
        }
    }


def main():
    with open(CONFIG_PATH, encoding="utf-8") as f:
        config = json.load(f)

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    for item_name, item_config in config.items():
        output_path = os.path.join(OUTPUT_DIR, f"{item_name}.json")
        item_json = build_item_json(item_config)

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(item_json, f, indent="\t", ensure_ascii=False)
            f.write("\n")

    print(f"Generated {len(config)} item definition files in {OUTPUT_DIR}")


if __name__ == "__main__":
    main()

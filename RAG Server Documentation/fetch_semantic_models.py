#!/usr/bin/env python3
"""Explicit installation of pinned public model artefacts, not an inference service."""
import argparse
import json
import subprocess
from pathlib import Path
from semantic_trial import digest

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--models",type=Path,required=True)
    a=p.parse_args()
    specs=json.loads(Path(__file__).with_name("semantic_model_manifest.json").read_text())
    for label,spec in specs.items():
        for name,sha in spec["files"].items():
            target=a.models/label/name
            target.parent.mkdir(parents=True,exist_ok=True)
            if target.exists() and digest(target)==sha:
                continue
            partial=target.with_suffix(target.suffix+".partial")
            url=f"https://huggingface.co/{spec['repo']}/resolve/{spec['revision']}/{name}"
            try:
                subprocess.run(["curl","--fail","--location","--silent","--show-error","--max-time","600",url,"-o",str(partial)],check=True)
                if digest(partial)!=sha:
                    raise ValueError(f"Hash mismatch: {name}")
                partial.replace(target)
            finally:
                partial.unlink(missing_ok=True)
        print(f"Verified {label}")
if __name__=="__main__":main()

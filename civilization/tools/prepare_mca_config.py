"""Prepare a fresh disposable MCA config without mutating a running profile.

Input must be a generated MCA 1.21.1 mca.json with matching tested keys.
Offline is the default; Player2 requires explicit consent from test players.
Never commit generated configs, which may contain personal or authentication data.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re

DEFAULT_POLICY=Path(__file__).resolve().parents[1]/"npc/mca_test_policy.json"
DEFAULT_CONTEXT=Path(__file__).resolve().parents[1]/"npc/world_context.txt"
MAX_CONTEXT=4096

PLAYER2={
    "villagerChatAIModel":"player2",
    "villagerChatAIEndpoint":"http://127.0.0.1:4315/v1/chat/completions",
    "villagerChatAIToken":"",
    "enableVillagerChatAI":True,
}


def prepare(config, policy, *, context=None, player2_consented=False):
    # Never produce a copy carrying secrets; users must start from a fresh profile.
    for key,value in config.items():
        if re.search(r"token|api_?key|secret|password",key,re.I) and value not in ("",None,False,{},[]):
            raise ValueError(f"nonempty credential-like field {key}; use a freshly generated config")
    patch=dict(policy)
    if player2_consented: patch.update(PLAYER2)
    if context is not None:
        # Java String length means UTF-16 code units; check code units, not just
        # Python code points. The native editor's limit is 4096.
        if len(context.encode("utf-16-le"))//2 > MAX_CONTEXT:
            raise ValueError("world context exceeds MCA's 4096 UTF-16 unit limit")
        patch["villagerChatAISystemPrompt"]=context
    for key,value in patch.items():
        if key not in config:
            raise ValueError(f"missing MCA config key {key}; inspect actual installed version")
        if type(config[key]) is not type(value):
            raise ValueError(f"unexpected data type for {key}")
    return {**config,**patch},sorted(patch)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("generated_config",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("--policy",type=Path,default=DEFAULT_POLICY)
    p.add_argument("--context",type=Path,help="approved context; omitted means retain generated context")
    p.add_argument("--player2-consented",action="store_true",help="enable local Player2 backend only after informed opt-in")
    args=p.parse_args()
    if args.generated_config.resolve()==args.output.resolve() or args.output.exists():
        p.error("output must be a fresh file, never the live input")
    try:
        config=json.loads(args.generated_config.read_text(encoding="utf-8"))
        policy=json.loads(args.policy.read_text(encoding="utf-8"))
        context=args.context.read_text(encoding="utf-8").strip() if args.context else None
        out,keys=prepare(config,policy,context=context,player2_consented=args.player2_consented)
    except (ValueError,OSError) as exc:
        p.exit(2,f"Config not written: {exc}\n")
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x",encoding="utf-8") as f:
        json.dump(out,f,indent=2,ensure_ascii=False); f.write("\n")
    print("Prepared offline config" if not args.player2_consented else "Prepared opt-in localhost Player2 config")
    print("Changed keys:",", ".join(keys))
    print("No live config was modified. Do not commit the generated file.")

if __name__=="__main__":main()

import json
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from prepare_mca_config import prepare,DEFAULT_POLICY,DEFAULT_CONTEXT

POLICY=json.loads(DEFAULT_POLICY.read_text())
def fixture():
    return {**{k:(not v if type(v) is bool else 4) for k,v in POLICY.items()},
        "villagerChatAIModel":"default","villagerChatAIEndpoint":"https://example.invalid/",
        "villagerChatAIToken":"","villagerChatAISystemPrompt":"","inworldAIToken":"",
        "elevenlabsPrivateAPIkey":"","otherSetting":"preserve me"}

class MCAConfigTests(unittest.TestCase):
    def test_offline_default_and_no_mutation(self):
        src=fixture()
        out,keys=prepare(src,POLICY)
        self.assertFalse(out["enableVillagerChatAI"])
        self.assertTrue(src["enableVillagerChatAI"])
        self.assertFalse(out["allowGrimReaper"])
        self.assertFalse(out["innSpawnsCultists"])
        self.assertEqual(out["otherSetting"],"preserve me")
        self.assertEqual(set(keys),set(POLICY))

    def test_player2_opt_in_keeps_tools_and_tts_off(self):
        prompt=DEFAULT_CONTEXT.read_text()
        out,_=prepare(fixture(),POLICY,context=prompt,player2_consented=True)
        self.assertTrue(out["enableVillagerChatAI"])
        self.assertEqual(out["villagerChatAIModel"],"player2")
        self.assertEqual(out["villagerChatAIEndpoint"],"http://127.0.0.1:4315/v1/chat/completions")
        self.assertFalse(out["villagerChatAIUseTools"])
        self.assertFalse(out["enableOnlineTTS"])
        self.assertEqual(out["villagerChatAISystemPrompt"],prompt)

    def test_schema_mismatch_fails(self):
        config=fixture();config.pop("allowGrimReaper")
        with self.assertRaises(ValueError):prepare(config,POLICY)
        config=fixture();config["allowGrimReaper"]="true"
        with self.assertRaises(ValueError):prepare(config,POLICY)

    def test_secret_rejected_without_exposing_value(self):
        config=fixture();config["villagerChatAIToken"]="dummy-test-credential"
        with self.assertRaisesRegex(ValueError,"villagerChatAIToken") as caught:prepare(config,POLICY)
        self.assertNotIn("dummy-test-credential",str(caught.exception))

    def test_context_length(self):
        with self.assertRaises(ValueError):prepare(fixture(),POLICY,context="x"*4097)
        with self.assertRaises(ValueError):prepare(fixture(),POLICY,context="😀"*2049)

if __name__=="__main__":unittest.main()

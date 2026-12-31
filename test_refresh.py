from urllib.error import HTTPError
import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

import refresh as crawler

NOW = datetime(2026, 12, 5, tzinfo=timezone.utc)


class DiscoveryTests(unittest.TestCase):
    def test_paper_terms_and_known_exclusion(self):
        positives = ["MiMo-V2-Flash", "Hy3 Preview", "Hunyuan-A13B", "KAT-V1", "KAT-Coder-V2.5", "Hy4-flash",
                     "LongCat-Flash", "ERNIE 4.5", "openPangu", "Ling-2.6",
                     "Ring-V2", "Pangu Ultra", "LLaDA2.1 model", "WeMM-Video", "Hy-Nomas", "MeiGen-MultiTalk", "OPSD-V", "InfiniteTalk: Audio-driven Video Generation", "ERNIE-ViLG 2.0", "Mage-VL-Cowork", "PanGu-α", "EnvACE-Qwen3-1.7B", "Vidu S3: Real-Time Interaction", "WavTTS: Towards High-Quality", "DLLM Agent: See Farther", "SoulX-Duplug: Plug-and-Play", "SoulX-Transcriber: A Robust End-to-End Framework", "Echo-Infinity: Learning Evolving Memory", "EchoWM: Open and Enterable", "EvoCUA: Evolving Computer Use Agents", "MemOCR: Layout-Aware Visual Memory", "LLaDA-UI: Bringing Block-wise Diffusion", "UI-Venus-2 Technical Report", "AgentDoG 1.5: A Lightweight Framework", "VidEmo: Affective-Tree Reasoning for Emotion-Centric Video Foundation Models", "StreamHOI: Interaction-aware Temporal Memory Adaptation for Streaming HOI Video Generation", "MovieRoll: A Systematic Framework for Rolling Out Long-Form Videos", "Scaling Mixture-of-Experts Video Pretraining for Embodied Intelligence"]
        negatives = ["KRAS Ring binding", "yearling variation", "Pangu Festival",
                     "KAT enzyme", "mimosa", "SHY3", "Hy3alpha", "Hyperscanning", "Infinite talking in dialogue", "WavTTSBench", "DLLM Agencies", "MyMemOCRStudy", "EvoCUAX", "VidEmoBench: Affective-Tree Reasoning", "StreamHOIBench: Interaction-aware Temporal Memory Adaptation", "MovieRollBench: A Systematic Framework for Rolling Out Long-Form Videos"]
        positives += ["DocPrompt: Large-scale continue pretrain for zero-shot and few-shot document question answering",
                      "From Relevance to Utility: Rubric Alignment in Yuanbao Search",
                      "LARF: Learning-aligned Reasoning Framework for Search Relevance"]
        negatives += ["DocPrompt: A Library for Writing Docs", "LARF: Linear Approximation with Random Features",
                      "Rubric alignment for grade-school essays"]
        names = positives + negatives + ["A Duplicate MiMo"] + ["MiMo already scored"]
        rows = [{"paper": {"id": f"2612.{i:05d}", "title": title}} for i, title in enumerate(names)]
        out = crawler.select([rows, rows], {f"2612.{len(names)-1:05d}"})
        self.assertEqual([x["title"] for x in out], positives + ["A Duplicate MiMo"])
        self.assertTrue(all(x["url"].startswith("https://arxiv.org/abs/") for x in out))

    def test_youtu_vl_2_report_and_exact_native_model_lead(self):
        title = 'Youtu-VL 2.0: Unlocking Native Multimodal Intelligence with Modality-Aware Capacity, Routing, and Memory'
        self.assertIsNotNone(crawler.TERMS.search(title))
        self.assertIsNone(crawler.TERMS.search('Youtu-VL 2.00: Unlocking Native Multimodal Intelligence'))
        vendor, owner, family = '腾讯', 'tencent', 'youtu_vl_a4b_original'
        self.assertIn((vendor, owner, family), crawler.ACCOUNTS)
        rows = [{'id': model, 'createdAt': '2026-11-22T00:00:00Z'} for model in [
            'tencent/Youtu-VL-A4B-Base', 'thirdparty/Youtu-VL-A4B-Base',
            'tencent/Youtu-VL-A4B-Base-FP8', 'tencent/Youtu-VL-A4B-Base-Eval',
            'tencent/Youtu-VL-4B-Instruct', 'tencent/Youtu-VL-A4B-Base-Reranker',
        ]]
        self.assertEqual([c['title'] for c in crawler.select_models(rows,vendor,owner,family,NOW)], ['Youtu-VL-A4B-Base'])
        self.assertEqual(crawler.select_models([dict(rows[0], createdAt='2026-01-23T09:05:10Z',
            lastModified='2026-11-22T00:00:00Z')], vendor,owner,family,NOW), [])

    def test_model_pin_uses_weight_upload_not_repository_creation_or_readme_touch(self):
        card = dict(vendor='腾讯', title='Youtu-VL-A4B-Base',
                    url='https://huggingface.co/tencent/Youtu-VL-A4B-Base', date='2026-01-23')
        dates = [(datetime(2026, 12, 15, 7, 48, 5, tzinfo=timezone.utc), False),
                 (datetime(2026, 12, 15, 7, 48, 6, tzinfo=timezone.utc), True),
                 (datetime(2027, 1, 30, tzinfo=timezone.utc), False)]
        for date, expected in dates:
            with self.subTest(date=date), patch('refresh.scan_sources', return_value=([], [])):
                cards, failures = crawler.scan_model_cards(date)
                self.assertEqual(bool(cards), expected)
                self.assertEqual(failures, [])
        with patch('refresh.scan_sources', return_value=([card], [])):
            cards, _ = crawler.scan_model_cards(dates[1][0])
        self.assertEqual(len(cards), 1)
        self.assertEqual(cards[0]['date'], '2026-12-15')
        self.assertTrue(cards[0]['url'].endswith('/tree/9e2570378cb49ec2c16820834412ba4d1da20b66'))

    def test_model_team_source_boundaries(self):
        cases = [
            ('DeepSeek','deepseek-ai','deepseek_flash1214_original','DeepSeek-V4.1-Flash-1214',['DeepSeek-V4.1-Flash-1214-GGUF','DeepSeek-V4.1-Flash-1017','DeepSeek-V4.1-Flash-12140']),
            ('百度','PaddleMIX','paddle_docbee_original','PPDocBee-2B-1129',['PPDocBee-7B-1210','PPDocBee-2B-1129-GGUF']),
            ('百度','PaddleMIX','paddle_docbee_original','PPDocBee2-3B',['PPDocBee2-3B-AWQ','PPDocBee2-30B']),
            ('快手','KlingTeam','kling_robomaster_original','RoboMaster',['RoboMaster-GGUF','RoboMaster-Eval','RoboMaster2']),
            ('地平线','HorizonRobotics','horizon_hwm0_original','HWM-0-RoboDojo',['HWM-0-Preview-RoboDojo','HWM-0-RoboTwin','HWM-0-RoboDojo-GGUF','HWM-0-RoboDojo-Eval']),
            ('百度','PaddlePaddle','paddle_formulanet_original','PP-FormulaNet-L',['PP-FormulaNet-S','PP-FormulaNet-L-ONNX','PP-FormulaNet-L-GGUF']),
            ('DexForce','RobbinWang123','dexforce_unitas_original','Unitas',['Unitas-Mixed','Unitas-Adapter','Unitas-GGUF']),
            ('美团','meituan-longcat','longcat_lsa_original','LongCat-Flash-Lite-Sparse',['LongCat-Flash-Lite-Sparse-GGUF','LongCat-Flash-Lite-Sparse-FP8','LongCat-Flash-Lite']),
            ('蚂蚁 inclusionAI','inclusionAI','ant_ling32_flash_original','Ling-3.2-flash',['Ling-3.2-flash-GGUF','Ling-3.2-flash-FP8-converted','Ling-3.2-flash-uncensored','Ling-3.20-flash']),
            ('X-LANCE', 'xcczach', 'xlance_xturnix_original', 'xturnix-pt', ['xturnix-pt-GGUF', 'xturnix-zh-base-ONNX', 'xturnix-zh-base2']),
            ('X-LANCE', 'xcczach', 'xlance_xturnix_original', 'xturnix-zh-base', ['xturnix-en-base', 'xturnix-pt-AWQ']),
            ('百度','baidu','baidu_unlimited_ocr_v1_original','Unlimited-OCR',['Unlimited-OCR-2','Unlimited-OCR-GGUF','Unlimited-OCR-AWQ']),
            ('商汤','sensenova','sense_realita_v1_original','SenseNova-Realita-V1.0',['SenseNova-Realita-V1.0-FP8','SenseNova-Realita-V1.0-GGUF','SenseNova-Realita-V1.01','SenseNova-Realita-V1.0-LightX2V']),
            ('Zyphra','Zyphra','zyphra_zaya15_diffusion_original','ZAYA1.5-8B-Diffusion',['ZAYA1.5-8B-Diffusion-FP8','ZAYA1.5-8B-Diffusion-GGUF','ZAYA1-8B']),
            ('字节跳动','ByteDance-Seed','seed_genfirst_original','GenFirst',['GenFirst-FP8','GenFirst-VAE']),
            ('蚂蚁 inclusionAI','inclusionAI','ant_ming_image02_design_original','Ming-Image-0.2-Design-Layer',['Ming-Image-0.2-Design-Layer-MLX','Ming-Image-0.1-Design-Layer','Ming-Image-0.2-Design-GGUF']),
            ('SpeechColab', 'Antares97', 'speechcolab_gigaspeech3_original', 'gigaspeech3_model', ['gigaspeech3_model-GGUF', 'gigaspeech3_model-v2', 'gigaspeech3-data']),
            ('百度', 'baidu', 'baidu_unlimited_svg_original', 'Unlimited-SVG', ['Unlimited-SVG-GGUF', 'Unlimited-SVG-ONNX', 'Unlimited-SVG-2']),
            ('Google DeepMind', 'google', 'google_magenta_mrt3_original', 'magenta-realtime-3', ['magenta-realtime-2', 'magenta-realtime-3-MLX', 'magenta-realtime-30']),
            ('X-LANCE', 'junxiliu', 'xlance_tiny_original', 'TinyAudio', ['TinyAudio-MF', 'TinyAudio-ONNX', 'TinyAudio-Bench']),
            ('X-LANCE', 'AndreasXi', 'xlance_meanaudio_original', 'MeanAudio', ['MeanAudio-ONNX', 'MeanAudio-GGUF', 'MeanAudio-Adapter']),
            ('X-LANCE', 'AndreasXi', 'xlance_resonate_original', 'Resonate', ['Resonate-PT', 'Resonate-GRPO-GGUF', 'Resonated']),
            ('小米', 'mispeech', 'xiaomi_dasheng_adopted', 'dasheng-0.6B', ['dasheng-1.2B', 'dasheng-0.6B-GGUF', 'dasheng-0.60B']),
            ('小米', 'mispeech', 'xiaomi_dasheng_adopted', 'dashengtokenizer', ['dashengtokenizer-ONNX', 'dashengtokenizer-adapter']),
            ('小米', 'mispeech', 'xiaomi_dasheng_gen_original', 'MiDashengLM-Gen', ['MiDashengLM-Gen-AWQ', 'MiDashengLM-Spatial', 'MiDashengLM-Gen2']),
            ('X-LANCE', 'HengtaoWu', 'x_lance_xlive_original', 'X-Live-Base', ['X-Live-Dual', 'X-Live-Base-GGUF', 'X-Live-Base-Adapter']),
            ('蚂蚁 inclusionAI', 'inclusionAI', 'ant_ring_lite_initial', 'Ring-lite', ['Ring-lite-2506', 'Ring-lite-2507', 'Ring-lite-distill-preview', 'Ring-lite-GPTQ']),
            ('美团','meituan-longcat','longcat_20_original','LongCat-2.0',
             ['LongCat-2.0-Preview','LongCat-2.0-GGUF','LongCat-2.01','LongCat-2.5']),
            ('蚂蚁 inclusionAI','inclusionAI','ant_ring_linear_original','Ring-flash-linear-2.0',
             ['Ring-mini-linear-2.0','Ring-flash-linear-2.0-128k','Ring-flash-linear-2.0-GPTQ-int4','Ring-flash-linear-2.01']),
            ('腾讯','Gander-Omni','gander_original','Gander',
             ['Gander-GGUF','Gander-Adapter','Gander2']),
            ('腾讯','kailinjiang','adatutorank_original','AdaTutoRank-8B',
             ['AdaTutoRank-8B-AWQ','AdaTutoRank-8B-Adapter','AdaTutoRank-80B']),
            ('BOSS直聘','Nanbeige','nanbeige_early_originals','Nanbeige4-3B-Base',
             ['Nanbeige4-3B-Thinking-2511','Nanbeige4-3B-Base-GGUF','Nanbeige4-3B-Base2']),
            ('BOSS直聘','Nanbeige','nanbeige_early_originals','Nanbeige4.1-3B',
             ['Nanbeige4.1-3B-GGUF','Nanbeige4.1-3B-Adapter','Nanbeige4.10-3B']),
            ('BOSS直聘','Nanbeige','nanbeige_early_originals','Nanbeige4.2-3B',
             ['Nanbeige4.2-3B-Base','Nanbeige4.2-3B-GGUF','Nanbeige4.20-3B']),
            ('BOSS直聘','Nanbeige','nanbeige_43_original','Nanbeige4.3-3B',
             ['Nanbeige4.2-3B','Nanbeige4.3-33B','Nanbeige4.3-3B-GGUF','Nanbeige4.3-3B-LoRA']),
            ('腾讯','tencent','yuanbao_reranker_v15_original','Tencent-Yuanbao-Reranker-v1.5-0.4B',
             ['Tencent-Yuanbao-Reranker-v1.5-2B','Tencent-Yuanbao-Reranker-v1.5-0.4B-AWQ',
              'Tencent-Yuanbao-Reranker-v1.50-0.4B','Yuanbao-Reranker-0.6B']),
            ('蚂蚁灵波','robbyant','robbyant_lingbot_world_map','lingbot-world-v2-14b-causal-pretrain',
             ['lingbot-world-v2-14b-causal-fast','lingbot-world-v2-14b-causal-pretrain-AWQ','lingbot-world-v2-1.3b-causal-fast']),
            ('蚂蚁灵波','robbyant','robbyant_lingbot_world_map','lingbot-map-v2-base-streaming',
             ['lingbot-map-v2-base-streaming-GGUF','lingbot-map2slam','lingbot-map-v2-base-streaming-eval']),
            ('小米','xiaomi-research','xiaomi_milmmt_originals','MiLMMT-46-12B-Pretrain',
             ['MiLMMT-46-12B-Pretrain-GGUF','MiLMMT-46-12B-Adapter','MiLMMT-46-12B-v1.01']),
            ('小米','xiaomi-research','xiaomi_milmmt_originals','MiLMMT-46-12B-v1.0',
             ['MiLMMT-46-12B-v1.0-FP8','MiLMMT-46-12B-v1.0-Bench']),
            ('百度','luyaojie','baidu_cas_uie_original','uie-base-en',
             ['uie-large-en','uie-base','uie-x-base','uie-base-en-GGUF','uie-base-en-adapter']),
            ('蚂蚁灵波','robbyant','robbyant_lingbot_first_generation','lingbot-world-base-cam',
             ['lingbot-world-base-cam-GGUF','lingbot-world-v2-base-cam','lingbot-world-base-act']),
            ('蚂蚁灵波','robbyant','robbyant_lingbot_first_generation','lingbot-va-base',
             ['lingbot-va-posttrain-robotwin','lingbot-va-base-AWQ','lingbot-vla-base']),
            ('蚂蚁灵波','robbyant','robbyant_lingbot_first_generation','lingbot-depth-pretrain-vitl-14-v0.5',
             ['lingbot-depth-pretrain-vitl-14-v0.51','lingbot-depth-pretrain-vitl-14-v0.5-GGUF']),
            ('小米','XiaomiMiMo','xiaomi_mimo_asr_original','MiMo-V2.5-ASR',
             ['MiMo-V2.5-ASR-GGUF','MiMo-V2.5-ASR-Tokenizer','MiMo-V2.50-ASR']),
            ('蚂蚁灵波','Robbyant-Research','robbyant_ppmem_original','PPMem',
             ['PPMem-LoRA','PPMem-GGUF','PPMemory','PPMem-eval']),
            ('小米','xiaomi-research','xiaomi_tts_prism_original','TTS-PRISM-7B',
             ['TTS-PRISM-7B-LoRA','TTS-PRISM-70B','TTS-PRISM-7B-GGUF']),
            ('蚂蚁灵波','robbyant','robbyant_lingbot_vision_vla','lingbot-vision-vit-giant',
             ['lingbot-vision-vit-giant-Adapter','lingbot-vision-vit-giant-GGUF']),
            ('蚂蚁灵波','robbyant','robbyant_lingbot_vision_vla','lingbot-vla-4b',
             ['lingbot-vla-4b-depth','lingbot-vla-4b-posttrain-robotwin','lingbot-vla-4b-AWQ']),
            ('蚂蚁灵波','robbyant','robbyant_lingbot_vision_vla','lingbot-vla-v2-6b',
             ['lingbot-vla-v2-6b-robotwin','lingbot-vla-v2-6b-GGUF','lingbot-vla-v2-60b']),
            ('小米','mispeech','xiaomi_dasheng_spatial','midashenglm-spatial',
             ['midashenglm-spatial-GGUF','midashenglm-spatial-Adapter','midashenglm-spatial2']),
            ('蚂蚁灵波','robbyant','robbyant_lingbot_video','lingbot-video-moe-30b-a3b',
             ['lingbot-video-moe-30b-a3b-AWQ','lingbot-video-moe-30b-a3b-Bench','LingBot-VLA-2.0','LingBot-World-2.0']),
            ('快手','KlingTeam','kling_media_releases','StreamHOI',
             ['StreamHOIBench','StreamHOI-LoRA','StreamHOI-GGUF','StreamHOI2','MODA']),
            ('快手','KlingTeam','kling_media_releases','VidEmo-3B',
             ['VidEmo-3B-GGUF','VidEmo-3B-LoRA','VidEmo-3B-Bench','VidEmo-30B','Uno']),
            ('快手','KlingTeam','kling_media_releases','VidEmo-7B',
             ['VidEmo-7B-AWQ','VidEmo-7B-Eval','VidEmo-7B-FP8','VidEmo-70B']),
            ('快手','KlingTeam','kling_world_releases','DecMem',
             ['DecMem-GGUF','DecMem-LoRA','DecMemory','DecMem-Bench']),
            ('快手','KlingTeam','kling_world_releases','HandsOnWorld',
             ['HandsOnWorld-Eval','HandsOnWorld-LoRA','HandsOnWorld2']),
            ('快手','KlingTeam','kling_world_releases','MultiShotMaster',
             ['MultiShotMaster-14B-GGUF','MultiShotMaster2','MultiShotMaster-Bench']),
            ('VoxDance Lab','VoxDance-Lab','voxmel','VoxMel-0.6B',
             ['VoxMel-0.6B-GGUF','VoxMel-0.6B-Eval','VoxMel-1.6B','VoxMelody']),
            ('小米','XiaomiRobotics','xiaomi_robotics_u','Xiaomi-Robotics-U0',
             ['Xiaomi-Robotics-U0-GGUF','Xiaomi-Robotics-U0-4B','Xiaomi-Robotics-U0-Sequence','Xiaomi-Robotics-U00','Xiaomi-Robotics-U0-Eval']),
            ('小米','XiaomiRobotics','xiaomi_robotics_u','Xiaomi-Robotics-U1',
             ['Xiaomi-Robotics-U1-AWQ','Xiaomi-Robotics-U11','Xiaomi-Robotics-U1-Eval']),
            ('上海人工智能实验室','Alpha-VLLM','lumina_dimoo','Lumina-DiMOO',
             ['Lumina-DiMOO-GGUF','Lumina-DiMOO-Diffusers','Lumina-DiMOO-Eval','Lumina-DiMOO2']),
            ('蚂蚁 inclusionAI','inclusionAI','llada_uni','LLaDA2.0-Uni',
             ['LLaDA2.0-Uni-GGUF','LLaDA2.0-Uni-Eval','LLaDA2.0-Uniform','LLaDA2.0-Mini']),
            ('上海人工智能实验室','AI45Research','agentdog_2','AgentDoG2-Qwen3.5-4B',
             ['AgentDoG2-Qwen3.5-4B-GGUF','AgentDoG2-Qwen3.5-40B','AgentDoG2-Qwen3.5-4B-Eval']),
            ('上海人工智能实验室','ninty-seven','stepguard','StepGuard',
             ['StepGuard-GGUF','StepGuard-Eval','StepGuard2','StepGuardian']),
            ('蚂蚁 inclusionAI','inclusionAI','ant_llada_ui_image_venus','LLaDA-UI',
             ['LLaDA-UI-GGUF','LLaDA-UI-Eval','LLaDA-UI2','LLaDA2.0-mini']),
            ('蚂蚁 inclusionAI','inclusionAI','ant_llada_ui_image_venus','LLaDA-Image',
             ['LLaDA-Image-GGUF','LLaDA-Image-Turbo','LLaDA-Image-Eval']),
            ('蚂蚁 inclusionAI','inclusionAI','ant_llada_ui_image_venus','UI-Venus-2-9B',
             ['UI-Venus-2-9B-GGUF','UI-Venus-2-90B','UI-Venus-2-27B','UI-Venus-1.5-Navi']),
            ('上海人工智能实验室','AI45Research','agentdog_15','AgentDoG1.5-Unified-Qwen3.5-4B',
             ['AgentDoG1.5-Unified-Qwen3.5-4B-GGUF','AgentDoG1.5-Unified-Qwen3.5-40B','AgentDoG2-Unified-Qwen3.5-4B']),
            ('美团','meituan-longcat','longcat_audiodit','LongCat-AudioDiT-1B',
             ['LongCat-AudioDiT-1B-GGUF','LongCat-AudioDiT-10B','LongCat-Audio-Codec','LongCat-AudioDiT-Eval']),
            ('美团','meituan-longcat','longcat_audiodit','LongCat-AudioDiT-3.5B',
             ['LongCat-AudioDiT-3.5B-Eval','LongCat-AudioDiT-3.51B','LongCat-AudioDiT-3.5B-AWQ']),
            ('美团','meituan-longcat','longcat_lite','LongCat-Flash-Lite',
             ['LongCat-Flash-Lite-FP8','LongCat-Flash-Lite-Sparse','LongCat-Flash-Lite2','LongCat-Flash-Prover']),
            ('美团','meituan','meituan_agent','EvoCUA-8B-20260105',
             ['EvoCUA-8B-20260105-GGUF','EvoCUA-8B-20260105-AWQ','EvoCUA-8B-202601051','EvoCUA-Eval']),
            ('美团','meituan','meituan_agent','EvoCUA-32B-20260105',
             ['EvoCUA-32B-20260105-GGUF','EvoCUA-32B-20260105-Eval','EvoCUA-32B-202601051','EvoCUA-Benchmark']),
            ('美团','meituan','meituan_agent','MemOCR-7B',
             ['MemOCR-7B-GGUF','MemOCR-7B-Eval','MemOCR-70B','MemOCR-7B-Index']),
            ('商汤','sensenova','looped_dit','Looped-DiT-B16',
             ['Looped-DiT-B16-GGUF','Looped-DiT-B160','Looped-DiT-B16-Eval','SenseNova-U1.5-8B-MoT']),
            ('美团','meituan-longcat','longcat_prover','LongCat-Flash-Prover',
             ['LongCat-Flash-Prover-Eval','LongCat-Flash-Prover-GGUF','LongCat-Flash-Prover2','LongCat-Flash']),
            ('中国电信','XingChen-AGI','xing_teleocr','Xing4.1-Preview',
             ['Xing4.1-Preview-FP8','Xing4.1-Preview-MindSpore','Xing4.0-29B-A4B','Xing4.1-Preview-Eval']),
            ('中国电信','XingChen-AGI','xing_teleocr','TeleOCR',
             ['TeleOCR-Bench','TeleOCR-GGUF','TeleOCR2','NaviDC-OCR']),
            ('腾讯','Yuanbao-Search','yuanbao_reranker','Yuanbao-Reranker-0.6B',
             ['Yuanbao-Reranker-0.6B-v1.5','Yuanbao-Reranker-0.6B-GGUF','Yuanbao-Reranker-0.61B','Yuanbao-Embedder-0.6B']),
            ('Soul App','Soul-AILab','soulx_media','SoulX-Podcast-1.7B',
             ['SoulX-Podcast-1.7B-Index','SoulX-Podcast-1.71B','SoulX-Duplug-0.6B']),
            ('Soul App','Soul-AILab','soulx_media','SoulX-Singer',
             ['SoulX-Singer-SVC','SoulX-Singer-Eval','SoulX-SingerBench','SoulX-Transcriber']),
            ('Soul App','Soul-AILab','soulx_media','SoulX-FlashTalk-14B',
             ['SoulX-FlashTalk-14B-GGUF','SoulX-FlashTalk-14B-Eval','SoulX-FlashTalk-140B']),
            ('京东','Echo-Team','echo_wm','Echo-WM',
             ['Echo-WM-GGUF','Echo-WM-Base','Echo-WMBench','Echo-Infinity']),
            ('Soul App','Soul-AILab','soulx_speech','SoulX-Duplug-0.6B',
             ['SoulX-Duplug-0.6B-Index','SoulX-Duplug-0.61B','SoulX-Podcast','SoulX-Duplug-Bench']),
            ('Soul App','Soul-AILab','soulx_speech','SoulX-Transcriber',
             ['SoulX-Transcriber-GGUF','SoulX-Transcriber-Eval','SoulX-TranscriberIndex','SoulX-Podcast']),
            ('京东','Echo-Team','echo_infinity','Echo-Infinity',
             ['Echo-Infinity-GGUF','Echo-Infinity-Eval','Echo-InfinityBench','JoyAI-Echo']),
            ('小米','xiaomi-research','xiaomi_seerray','Xiaomi-OCR-0',
             ['Xiaomi-OCR-0-GGUF','Xiaomi-OCR-0-Eval','Xiaomi-OCR-01','MiMo-V2-Flash']),
            ('小米','xiaomi-research','xiaomi_seerray','Xiaomi-Lens-0',
             ['Xiaomi-Lens-0-GGUF','Xiaomi-Lens-0-Eval','Xiaomi-Lens-01','MiMo-V2-Flash']),
            ('高德','acvlab','abot_ocr','ABot-OCR',
             ['ABot-OCR-GGUF','ABot-OCR-Bench','ABot-OCR-Index','ABot-World-0-5-5B-Iris']),
            ('美团','meituan-longcat','longcat_avatar','LongCat-Video-Avatar-1.6',
             ['LongCat-Video-Avatar-1.6-GGUF','LongCat-Video-Avatar-1.61','LongCat-Video-Avatar-1.6-Index','LongCat-Next']),
            ('华为','Team-ACE','toolace','ToolACE-2.5-Llama-3.1-8B',
             ['ToolACE-2.5-Llama-3.1-8B-GGUF','ToolACE-2.5-Llama-3.1-8B-Eval','ToolACE-2.5-Llama-3.1-8B0','EnvACE-Qwen3-8B']),
            ('华为','Team-ACE','toolace','ToolACE-8B',
             ['ToolACE','ToolACE-8B-GGUF','ToolACE-8B-Instruct','ToolACE-8B-Benchmark']),
            ('腾讯','Team-ACE','envace','EnvACE-Qwen3-8B',
             ['EnvACE-Qwen3-8B-GGUF','EnvACE-Qwen3-8B-Eval','EnvACE-Qwen3-8Bbench','ToolACE-2.5-Llama-3.1-8B']),
            ('腾讯','Team-ACE','envace','EnvACE-Qwen3-1.7B',
             ['EnvACE-Qwen3-1.7B-GGUF','EnvACE-Qwen3-1.7B-Instruct','EnvACE-Qwen3-1.7B-Index','EnvACE-Qwen3-1.7B0']),
            ('商汤','sensenova','sensenova_u','SenseNova-U1.5-8B-MoT',
             ['SenseNova-U1.5-8B-MoT-GGUF','SenseNova-U1.5-8B-MoT-Eval','SenseNova-U1.5-8B-MoTbench','SenseNova-U1.5']),
            ('微软研究院','microsoft','mage','Mage-VL-Cowork',
             ['Mage-VL-Cowork-GGUF','Mage-VL-Cowork-Eval','Mage-VL-CoworkBench','Mage-ViT','Magentic-UI']),
            ('微软研究院','microsoft','mage','Mage-Flow-Edit-Turbo',
             ['Mage-Flow-Edit-Turbo-GGUF','Mage-Flow-Edit-Turbo-Eval','Mage-Flow-Edit-TurboBench','Mage-Flowish']),
            ('米哈游','THUSI-Lab','gamescaling','GameScaling-9B-S3',
             ['GameScaling','GameScaling-9B-S3-GGUF','GameScaling-9B-S3-Eval','GameScaling-9B-S31','GameDojo']),
            ('高德','acvlab','abot_world_iris','ABot-World-0-5-5B-Iris',
             ['ABot-World-0-5-5B-Iris-GGUF','ABot-World-0-5-5B-Iris-Eval','ABot-World-0-5-5B-IrisBench','FantasyDecoder']),
            ('生数科技','motus-robotics','motus2_stage1','Motus2_stage1',
             ['Motus2_stage1-GGUF','Motus2_stage1-eval','Motus2_stage10','Motus2_stage2']),
            ('生数科技','GensPI','vidu_s3','Vidu-S3',
             ['Vidu-S3-GGUF','Vidu-S3-Eval','Vidu-S3-Game','Vidu-S30','Motubrain2.0-Base']),
            ('生数科技','GensPI','motubrain_base','Motubrain2.0-Base',
             ['Motubrain2.0-Base-GGUF','Motubrain2.0-Base-Eval','Motubrain2.0-Baseball','Vidu-S3']),
            ('小红书','dots-studio','dots_tts','dots.tts.edit',
             ['dots.tts.edit-GGUF','dots.tts.editor','dots.tts2','dots.vlm1']),
            ('快手','KlingTeam','kling_dub','X-Dub',['X-Dub-GGUF','X-Dubbing','KLING','OmniAvatar']),
            ('快手','KlingTeam','kling_dub','UnityVideo',['UnityVideoGGUF','UnityVideo-GGUF','UnityVideoBench']),
            ('快手','KlingTeam','kling_dub','ShotStream',['ShotStream-GGUF','ShotStreamBench','TimePLE','PixelMoE']),
            ('快手','KlingTeam','kling_dub','UniVideo',['UniVideoBench','UniVideo-GGUF']),
            ('快手','KlingTeam','kling_dub','SVG-T2I',['SVG-T2I-GGUF','SVG-T2Ibench','Unlimited-SVG']),
            ('模思智能','OpenMOSS-Team','openmoss','MOVA-720p',['MOVA-720p-GGUF','MOVA-720preview','MOVA-Bench']),
            ('模思智能','OpenMOSS-Team','openmoss','MOSS-TTS-Local-Transformer',
             ['MOSS-TTSD','MOSS-TTS-GGUF','MOSS-SoundEffect','MOSS-TTS-Nano-100M-ONNX']),
            ('模思智能','OpenMOSS-Team','openmoss','MOSS-Audio-8B-Thinking',
             ['MOSS-Audio-8B-ONNX','MOSS-Audio-Tokenizer','MOSS-Audio-8Bench']),
            ('蚂蚁 inclusionAI','inclusionAI','ling_ring','SingVL_S1_27B',
             ['SingVL_benchmark','SingVL_S1_27B-GGUF','SingVL_S1_27Bbench']),
            ('百度','PaddlePaddle','paddleocr_vl','PaddleOCR-VL-1.8',
             ['PaddleOCR-VL-1.8-GGUF','PaddleOCR-VL-1.8b','PP-OCRv6','PaddleOCR-VL']),
            ('美团','UITron-hub','uitron','MobileDreamer',
             ['MobileDreamer-GGUF','MobileDreamerBench','UITars','TreeCUA']),
        ]
        for vendor,owner,family,valid,invalid in cases:
            self.assertIn((vendor,owner,family),crawler.ACCOUNTS)
            rows=[dict(id=f'{owner}/{x}', createdAt='2026-12-01T00:00:00Z') for x in [valid,*invalid]]
            rows.append(dict(id=f'mirror/{valid}', createdAt='2026-12-02T00:00:00Z'))
            self.assertEqual([c['title'] for c in crawler.select_models(rows,vendor,owner,family,NOW)], [valid])

    def test_codefuse_only_accepts_generative_cgm_cards(self):
        self.assertIn(('蚂蚁 CodeFuse', 'codefuse-ai', 'codefuse_cgm'), crawler.ACCOUNTS)
        ids=['codefuse-ai/CodeFuse-CGM-72B', 'codefuse-ai/CodeFuse-CGM-72B-GGUF',
             'codefuse-ai/F2LLM-8B', 'codefuse-ai/CodeFuse-CGMish', 'mirror/CodeFuse-CGM-72B']
        rows=[dict(id=i, createdAt='2026-12-01T00:00:00Z') for i in ids]
        cards=crawler.select_models(rows,'蚂蚁 CodeFuse','codefuse-ai','codefuse_cgm',NOW)
        self.assertEqual([c['url'] for c in cards], ['https://huggingface.co/'+ids[0]])

    def test_cards_group_artifacts_but_keep_distinct_versions(self):
        def card(name, date="2026-11-30", owner="XiaomiMiMo", **extra):
            return {"id": f"{owner}/{name}", "createdAt": date+"T00:00:00Z", **extra}
        rows = [card("MiMo-V2.6-Flash"),
                card("MiMo-V2.6-Flash-Chat", "2026-12-01"),
                card("MiMo-V2.7-Flash-Instruct"),
                card("MiMo-V2.6-Flash-GGUF", "2026-12-02"),
                card("MiMo-V2.6-Flash-W4A16", "2026-12-03"),
                card("MiMo-V2.6-Flash-FP8", "2026-12-04"),
                card("MiMo-V2.9", owner="unrelated"),
                card("MiMo-V2.9", private=True),
                card("MiMo-V2.9", "2026-09-01"),
                card("MiMo-V2.9", "2026-12-11"),
                card("MiMosa-V3")]
        out = crawler.select_models(rows, "小米", "XiaomiMiMo", "mimo", NOW)
        self.assertEqual([x["title"] for x in out], ["MiMo-V2.6-Flash", "MiMo-V2.7-Flash-Instruct"])
        self.assertNotEqual(crawler.model_group("Hy3-7B-Chat"), crawler.model_group("Hy3-70B-Chat"))
        self.assertNotEqual(crawler.model_group("Hy3-Flash"), crawler.model_group("Hy3-Pro"))

    def test_official_base_is_distinct_but_bf16_sibling_is_grouped(self):
        def card(name, date):
            return {"id": f"baidu/{name}", "createdAt": date + "T00:00:00Z"}
        base = card("ERNIE-5.5-Flash-Base", "2026-11-05")
        bf16 = card("ERNIE-5.5-Flash-Base-BF16", "2026-11-30")
        preview = card("ERNIE-5.5-Flash-Preview", "2026-11-11")
        quant = card("ERNIE-5.5-Flash-Base-FP8", "2026-12-01")
        results = crawler.select_models([base, bf16, preview, quant], "百度", "baidu", "ernie", NOW)
        self.assertEqual([x["title"] for x in results], ["ERNIE-5.5-Flash-Base", "ERNIE-5.5-Flash-Preview"])
        self.assertEqual(crawler.select_models([bf16], "百度", "baidu", "ernie", NOW)[0]["title"],
                         "ERNIE-5.5-Flash-Base-BF16")

    def test_official_jd_cards_exclude_packaging_and_cross_account(self):
        def card(name, day, owner='jdopensource'):
            return {'id': owner+'/'+name, 'createdAt': f'2026-11-{day:02d}T00:00:00Z'}
        cards = [
            card('JoyAI-VL-Interaction', 20),
            card('JoyAI-RA-0.1', 19),
            card('JoyAI-Echo', 18),
            card('JoyAI-Video-Edit-Diffusers', 29),
            card('JoyAI-Image-Edit-ComfyUI', 28),
            card('JoyAI-VL-Interaction-NVFP4', 27),
            card('JoyAI-LLM-Flash', 30, 'not-jd'),
            card('JoySafety', 30),
        ]
        self.assertIn(('京东', 'jdopensource', 'joyai'), crawler.ACCOUNTS)
        out = crawler.select_models(cards, '京东', 'jdopensource', 'joyai', NOW)
        self.assertEqual([x['title'] for x in out], ['JoyAI-VL-Interaction', 'JoyAI-RA-0.1'])
        self.assertEqual(crawler.select_models(cards[2:3], '京东', 'jdopensource', 'joyai', NOW)[0]['title'], 'JoyAI-Echo')

    def test_pan2_and_longlive_accept_only_official_learned_model_cards(self):
        for vendor, account, family, canon, blocked in [
            ('MBZUAI IFM', 'IFM', 'ifm_pan', ['PAN2'],
             ['PAN2-RBench', 'PAN2-GGUF', 'Pano2']),
            ('NVIDIA', 'Efficient-Large-Model', 'nvidia_longlive',
             ['LongLive-1.3B', 'LongLive-2.0-5B'],
             ['LongLive-2.0-5B-NVFP4-S4', 'LongLive-2.0-5B-Eval']),
        ]:
            self.assertIn((vendor, account, family), crawler.ACCOUNTS)
            cards=[{'id': owner+'/'+name, 'createdAt': '2026-11-22T00:00:00Z'}
                   for owner,name in [(account,n) for n in canon+blocked]+[('mirror',canon[0])]]
            self.assertCountEqual([x['title'] for x in crawler.select_models(
                cards, vendor, account, family, NOW)], canon)

    def test_horizon_smallthinker_and_longlive_new_original_cards(self):
        for vendor, account, family, originals, excluded in [
            ('MBZUAI IFM', 'IFM', 'ifm_k2_horizon', ['K2-Horizon-375B-A23B'],
             ['K2-Horizon-375B-A23B-NVFP4', 'K2-Horizon-375B-A23B-Eval']),
            ('本智激活（Tiiny AI）', 'Tiiny', 'tiiny_smallthinker',
             ['SmallThinker-4BA0.6B-Instruct', 'SmallThinker-21BA3B-Instruct'],
             ['SmallThinker-4BA0.6B-Instruct-GGUF', 'SmallThinker-21BA3B-Instruct-Eval']),
            ('NVIDIA', 'Efficient-Large-Model', 'nvidia_longlive',
             ['Long-WAM-LIBERO-IDM', 'Agentic-LongLive-Planner-Qwen3-8B'],
             ['Long-WAM-LIBERO-IDM-Eval', 'Agentic-LongLive-Planner-Qwen3-8B-GGUF']),
        ]:
            self.assertIn((vendor, account, family), crawler.ACCOUNTS)
            cards=[{'id': owner+'/'+name, 'createdAt': '2026-11-22T00:00:00Z'}
                   for owner,name in [(account,n) for n in originals+excluded]+[('mirror',originals[0])]]
            self.assertCountEqual([x['title'] for x in crawler.select_models(
                cards, vendor, account, family, NOW)], originals)

    def test_xiaomi_embodied_exact_report_and_original_release(self):
        vendor,owner,family='小米','xiaomi-research','xiaomi_onevl_original'
        names=['OneVL_NAVSIM','OneVL_NAVSIM-FP8','OneVL_NAVSIM-Adapter','OneVL_NAVSIM-v2']
        cards=[{'id': k,'createdAt':'2026-11-20T00:00:00Z'} for k in
               [*[owner+'/'+n for n in names],'mirror/'+names[0]]]
        self.assertIn((vendor,owner,family),crawler.ACCOUNTS)
        self.assertEqual([x['title'] for x in crawler.select_models(
            cards,vendor,owner,family,NOW)],names[:1])
        for t in ['XEmbodied: A Foundation Model with Enhanced Geometric and Physical Cues',
                  'Xiaomi OneVL: One-Step Latent Reasoning and Planning']:
            self.assertIsNotNone(crawler.TERMS.search(t),t)
        self.assertIsNone(crawler.TERMS.search('OneVL-NAVSIM-GGUF: One-Step Latent Reasoning'))

    def test_prism_omniweaving_and_longcat_image_originals(self):
        for vendor,owner,family,name,extras in [
            ('腾讯','FrancisRing','prism_hunyuan_original','Prism',['Prism-Pro','Prism-FP8']),
            ('腾讯','tencent','omniweaving_original','HY-OmniWeaving',['HY-OmniWeaving-FP8','HY-OmniWeaving-Adapter']),
            ('美团','meituan-longcat','longcat_image_original','LongCat-Image',['LongCat-Image-Edit','LongCat-Image-Turbo']),
        ]:
            cards=[{'id': k,'createdAt':'2026-11-20T00:00:00Z'} for k in
                   [*[owner+'/'+n for n in [name,*extras]],'mirror/'+name]]
            self.assertIn((vendor,owner,family),crawler.ACCOUNTS)
            self.assertEqual([x['title'] for x in crawler.select_models(
                cards,vendor,owner,family,NOW)],[name])
        self.assertIsNotNone(crawler.TERMS.search('Prism: Dynamic Sparse Attention for Native 2K'))
        self.assertIsNotNone(crawler.TERMS.search('OmniWeaving: Towards Unified Video Generation'))
        self.assertIsNotNone(crawler.TERMS.search('LongCat-Image Technical Report'))
        self.assertIsNone(crawler.TERMS.search('Prism-Pro: Dynamic Sparse Attention for Native 2K'))

    def test_longcat_video_variants_and_unidrive_report(self):
        owner='meituan-longcat'
        cases={
            'longcat_video_original':'LongCat-Video',
            'longcat_video_avatar15_original':'LongCat-Video-Avatar-1.5',
            'longcat_avatar':'LongCat-Video-Avatar-1.6',
        }
        names=[*cases.values(),'LongCat-Video-FP8','LongCat-Video-Avatar-1.5-INT8',
               'LongCat-Video-Avatar-1.51','LongCat-Video-Avatar-1.6-Index']
        cards=[{'id':prefix+'/'+name,'createdAt':'2026-11-20T00:00:00Z'}
               for prefix in (owner,'mirror') for name in names]
        for family,name in cases.items():
            self.assertIn(('美团',owner,family),crawler.ACCOUNTS)
            self.assertEqual([x['title'] for x in crawler.select_models(cards,'美团',owner,family,NOW)],[name])
        self.assertIsNotNone(crawler.TERMS.search(
            'UniDriveVLA: Unifying Understanding, Perception, and Action Planning'))
        self.assertIsNone(crawler.TERMS.search('UniDriveVLA-GGUF: Unifying Understanding, Perception, and Action Planning'))

    def test_longcat_25_uses_exact_official_route(self):
        owner = 'meituan-longcat'
        candidates = [{'id': owner + '/' + n, 'createdAt': '2026-11-20T00:00:00Z'}
                      for n in ['LongCat-2.5', 'LongCat-2.5-FP8', 'LongCat-2.5-LoRA', 'LongCat-2.6']]
        exact = crawler.select_models(candidates, '美团', owner, 'longcat_25_original', NOW)
        broad = crawler.select_models(candidates, '美团', owner, 'longcat', NOW)
        self.assertEqual([x['title'] for x in exact], ['LongCat-2.5'])
        self.assertEqual([x['title'] for x in broad], ['LongCat-2.6'])

    def test_avatar_initial_nava_and_dspark_exact_release_cards(self):
        for vendor,owner,family,expected,excluded in [
            ('地平线','HorizonRobotics','horizon_holobrain_original',['HoloBrain_v0.0_GD','HoloBrain_v0.0_Qwen'],['HoloBrain_v0.5','HoloBrain_v0.0_GD-GGUF']),
            ('地平线','HorizonRobotics','horizon_holobrain05_original',['HoloBrain_v0.5','HoloBrain-v0.5-Discrete'],['HoloBrain_v0.5_sim','HoloBrain-v0.5-Discrete-GGUF','HoloBrain_v0.0_Qwen']),
            ('地平线','HorizonRobotics','horizon_uni3r_original',['Uni3R'],['Uni3R-GGUF','Uni3R-Mirror','Uni3R-v2']),
            ('地平线','HorizonRobotics','horizon_nodrift3r_original',['NoDrift3R'],['NoDrift3R-FP8','NoDrift3R-Eval','NoDrift3R-v2']),
            ('阿里巴巴', 'Alibaba-DAMO-Academy', 'damo_rynnbrain_original', ['RynnBrain-2B', 'RynnBrain-8B'], ['RynnBrain-8B-GGUF', 'RynnBrain1.1-2B', 'RynnBrain-8B-Mirror']),
            ('阿里巴巴', 'Alibaba-DAMO-Academy', 'damo_rynnbrain11_original', ['RynnBrain1.1-2B', 'RynnBrain1.1-9B'], ['RynnBrain1.1-2B-GGUF', 'RynnBrain1.1-2B-LoRA', 'RynnBrain-8B']),
            ('阿里巴巴', 'Alibaba-DAMO-Academy', 'damo_rynnunify_original', ['RynnUnify-Base'], ['Rynn-VP', 'RynnUnify-Base-FP8', 'RynnUnify-WAM-RoboCasa', 'RynnUnify-Agentic-Reasoner']),
            ('阿里巴巴', 'Alibaba-DAMO-Academy', 'damo_holoct_original', ['HoloCT-4B', 'HoloCT-8B'], ['HoloCT-8B-LoRA', 'HoloCT-4B-GGUF', 'HoloCT-Data']),
            ('MolinX', 'molinx-ai', 'molinx_neso_original', ['Neso-4B', 'Neso-27B'], ['Neso-4B-GGUF', 'Neso-27B-LoRA', 'Neso-18K']),
            ('阿里巴巴', 'Alibaba-DAMO-Academy', 'damo_rynnvla_latent_original', ['RynnVLA-Latent-2B', 'RynnVLA-Latent-4B'], ['RynnLAM', 'RynnVLA-Latent-4B-GGUF', 'RynnVLA-Latent-4B-adapter']),
            ('阿里巴巴', 'Alibaba-DAMO-Academy', 'damo_rynnworld_latent_original', ['RynnWorld-Latent'], ['RynnWorld-Latent-FP8', 'RynnWorld-4D']),
            ('阿里巴巴', 'Alibaba-DAMO-Academy', 'damo_rynnvla002_original', ['RynnVLA-002'], ['RynnVLA-001', 'RynnVLA-002-LoRA', 'RynnVLA-002-Mirror']),
            ('阿里巴巴', 'Alibaba-DAMO-Academy', 'damo_rynnworld_4d_original', ['RynnWorld-4D'], ['RynnWorld-4D-FP8', 'RynnWorld-4D-Policy']),
            ('阿里巴巴', 'Alibaba-DAMO-Academy', 'damo_rynnworld_teleop_original', ['RynnWorld-Teleop', 'RynnWorld-Teleop-Causal'], ['RynnWorld-Teleop-LoRA', 'RynnWorld-Teleop-Causal-INT8']),
            ('阿里巴巴', 'Alibaba-DAMO-Academy', 'damo_worldvla_original', ['WorldVLA'], ['WorldVLA-GGUF', 'WorldVLA-Mirror', 'RynnVLA-001-7B-Base']),
            ('阿里巴巴', 'Alibaba-DAMO-Academy', 'damo_rynnvla001_original', ['RynnVLA-001-7B-Base'], ['RynnVLA-001-7B-Base-FP8', 'RynnVLA-002']),
            ('阿里巴巴', 'Alibaba-DAMO-Academy', 'damo_rynnec_original', ['RynnEC-2B', 'RynnEC-7B'], ['RynnEC-Bench', 'RynnEC-2B-GGUF']),
            ('阿里巴巴', 'Alibaba-DAMO-Academy', 'damo_rynnvalue_original', ['RynnValue-4B', 'RynnValue-8B'], ['RynnValue-4B-Quantile', 'RynnValue-8B-GGUF']),
            ('阶跃星辰', 'stepfun-ai', 'step_nextstep1_original', ['NextStep-1-Large'], ['NextStep-1-Large-Edit', 'NextStep-1.1', 'NextStep-1-Large-GGUF']),
            ('智谱', 'zai-org', 'zai_ui2code_n_original', ['UI2Code_N'], ['UI2Code_N-GGUF', 'UI2Code_N-LoRA', 'UI2Code_N-FP8']),
            ('华为', 'paris-noah', 'huawei_mantisv2_original', ['MantisV2'], ['MantisV2-INT8', 'MantisV2-Demo', 'MantisPlus']),
            ('智谱', 'zai-org', 'zai_glm5_reviewed', ['GLM-5.1', 'GLM-5.2'], ['GLM-5.1-GGUF', 'GLM-5.2-FP8', 'GLM-5']),
            ('智谱', 'zai-org', 'zai_cogvideox_reviewed', ['CogVideoX-5b'], ['CogVideoX-5b-I2V', 'CogVideoX1.5-5B', 'CogVideoX-5b-GGUF']),
            ('智谱', 'zai-org', 'zai_cogview_reviewed', ['CogView4-6B', 'CogView3-Plus-3B'], ['CogView4-6B-GGUF', 'CogView3-Plus-3B-LoRA']),
            ('智谱', 'zai-org', 'zai_glm_image_original', ['GLM-Image'], ['GLM-Image-FP8', 'GLM-Image-LoRA']),
            ('智谱', 'zai-org', 'zai_glmtts_original', ['GLM-TTS'], ['GLM-TTS-GGUF', 'GLM-TTS-Voicepack']),
            ('智谱', 'zai-org', 'zai_scail2_original', ['SCAIL-2'], ['SCAIL-2-GGUF', 'SCAIL-2-Adapter', 'SCAIL']),
            ('阶跃星辰', 'stepfun-ai', 'step_nextstep11_original', ['NextStep-1.1', 'NextStep-1.1-Pretrain'], ['NextStep-1-Large', 'NextStep-1.1-GGUF', 'NextStep-1.1-Pretrain-INT8']),
            ('阶跃星辰', 'stepfun-ai', 'step37_flash_original', ['Step-3.7-Flash'], ['Step-3.7-Flash-GGUF', 'Step-3.5-Flash', 'Step-3.7-Flash-Thinking']),
            ('华为', 'paris-noah', 'huawei_tabby_original', ['Tabby', 'Tabby-Pretrain'], ['Tabby-Prompt', 'Tabby-LoRA', 'Tabby-Pretrain-GGUF']),
            ('华为', 'SmallGuanjun', 'huawei_unilat3d_original', ['UniLat3D'], ['UniLat3D-GGUF', 'UniLat3D-Mirror', 'UniLat3D-MeshDecoder']),
            ('阶跃星辰', 'stepfun-ai', 'step5_preview_original', ['Step-5-Preview-BF16'], ['Step-5-Preview-FP8', 'Step-5-Preview-GGUF', 'Step-5']),
            ('阿里巴巴', 'Alibaba-DAMO-Academy', 'damo_lumos_1_original', ['Lumos-1'], ['Lumos-1-GGUF', 'Lumos-1-SFT', 'Lumos-1-Nexus', 'Lumos-1-LoRA']),
            ('阿里巴巴', 'Alibaba-DAMO-Academy', 'damo_lumos_x_original', ['LumosX'], ['LumosX-GGUF', 'LumosX-PG', 'LumosX-LoRA', 'UniLumos']),
            ('腾讯','tencent','tencent_hy_world2_original',['HY-World-2.0'],['HY-World-2.0-GGUF','HY-World-2.0-Mirror','HY-World-2.1']),
            ('腾讯','tencent','tencent_worldplay_original',['HY-WorldPlay'],['HY-WorldPlay-FP8','HY-WorldPlay-Eval','HY-WorldPlay2']),
            ('腾讯','tencent','tencent_voyager_original',['HunyuanWorld-Voyager'],['HunyuanWorld-Voyager-FP8','HunyuanWorld-Voyager-Adapter','HunyuanWorld-Mirror']),
            ('蚂蚁 inclusionAI', 'inclusionAI', 'ant_ming_flash_omni_original', ['Ming-flash-omni-Preview', 'Ming-flash-omni-2.0'], ['Ming-flash-omni-2.0-GGUF', 'Ming-flash-omni-Preview-Mirror', 'Ming-flash-omni-3.0']),
            ('蚂蚁 inclusionAI', 'inclusionAI', 'ant_ming_lite_uni_original', ['Ming-Lite-Uni'], ['Ming-Lite-Uni-GGUF', 'Ming-Lite-Uni-LoRA']),
            ('蚂蚁 inclusionAI', 'inclusionAI', 'ant_ming_lite_omni_original', ['Ming-Lite-Omni', 'Ming-Lite-Omni-1.5'], ['Ming-Lite-Omni-FP8', 'Ming-Lite-Omni-1.6']),
            ('蚂蚁 inclusionAI', 'inclusionAI', 'ant_zwz_initial_original', ['ZwZ-8B'], ['ZwZ-8B-Adapter', 'ZwZ2-4B', 'ZwZ-8B-GGUF']),
            ('蚂蚁 inclusionAI', 'inclusionAI', 'ant_ming_videomar_original', ['Ming-VideoMAR'], ['Ming-VideoMAR-FP8', 'Ming-VideoMAR-2.0']),
            ('美团', 'meituan-longcat', 'longcat_25_original', ['LongCat-2.5'], ['LongCat-2.5-GGUF', 'LongCat-2.5-LoRA', 'LongCat-2.6']),
            ('腾讯', 'TencentARC', 'tencent_gae_d64_original', ['GAE-D64-1B'], ['GAE-D64-1B-FP8', 'GAE-D32-1B', 'GAE-D64-1B-LoRA']),
            ('腾讯', 'TencentARC', 'tencent_rolling_forcing_original', ['RollingForcing'], ['RollingForcing-GGUF', 'RollingForcing-Mirror', 'RollingForcing-LoRA']),
            ('腾讯', 'TencentARC', 'tencent_worldcrafter_base_original', ['WorldCrafter-Base'], ['WorldCrafter-Base-FP8', 'WorldCrafter-Adapter', 'WorldCrafter-LoRA']),
            ('蚂蚁 inclusionAI', 'inclusionAI', 'ant_ming_uniaudio_original', ['Ming-UniAudio-16B-A3B'], ['Ming-UniAudio-16B-A3B-GGUF', 'Ming-UniAudio-Edit', 'Ming-UniAudio-16B-A3B-FP8']),
            ('腾讯','TencentARC','tencent_multics_original',['Multics'],['Multics-GGUF','Multics-Eval','Multics-Mirror']),
            ('快手','Kwai-Kolors','kwaikolors_cotyle_original',['CoTyle'],['CoTyle-Mirror','CoTyle-Style-LoRA','CoTyle-GGUF']),
            ('腾讯','TencentARC','tencent_looking_ahead_original',['Looking-Ahead'],['Looking-Ahead-GGUF','Looking-Ahead-Dataset','Looking-Ahead-LoRA']),
            ('地平线','HorizonRobotics','horizon_cogwam_original',['CogWAM'],['CogWAM-GGUF','CogWAM-v2','ReWAM']),
            ('地平线','HorizonRobotics','horizon_ego4wam_original',['Ego4WAM'],['Ego4WAM-GGUF','Ego4WAMv2','EgoWAM','CogWAM']),
            ('百度','ernie-research','baidu_ernie_code_original',['ernie-code-560m'],['ernie-code-560m-fp16','ernie-code-small','ernie-code-560m-ONNX']),
            ('美团','meituan-longcat','longcat_avatar_initial_original',['LongCat-Video-Avatar'],
             ['LongCat-Video-Avatar-1.5','LongCat-Video-Avatar-1.6','LongCat-Video-Avatar-INT8']),
            ('百度','baidu','baidu_nava_original',['NAVA'],['NAVA-XL','NAVA-FP8','NAVA_Eval']),
            ('DeepSeek','deepseek-ai','deepseek_dspark_original',
             ['DeepSeek-V4-Flash-DSpark','DeepSeek-V4-Pro-DSpark'],
             ['DeepSeek-V4-Flash-DSpark-GGUF','DeepSeek-V4-Flash-0731','DeepSeek-V4-Flash-v2-DSpark']),
        ]:
            cards=[{'id':o+'/'+n,'createdAt':'2026-11-20T00:00:00Z'}
                   for o in (owner,'mirror') for n in [*expected,*excluded]]
            self.assertIn((vendor,owner,family),crawler.ACCOUNTS)
            self.assertEqual(sorted(x['title'] for x in crawler.select_models(cards,vendor,owner,family,NOW)),sorted(expected))
        for title in ('Ego4WAM: What Matters When Scaling Egocentric Human Data for Robot Learning?',
                      'ERNIE-Code: Beyond English-Centric Cross-lingual Pretraining for Programming Languages',
                      'ERNIE-ViLG: Unified Generative Pre-training for Bidirectional Vision-Language Generation',
                      'HoloBrain-0 Technical Report', 'HoloBrain-0.5 Technical Report',
                      'CogWAM: Aligning Semantic Cognition with World Action Modeling via Event-Driven Interfaces',
                      'Auxiliary-Loss-Free Load Balancing Strategy for Mixture-of-Experts',
                      'mHC: Manifold-Constrained Hyper-Connections',
                      'Conditional Memory via Scalable Lookup: A New Axis of Sparsity for Large Language Models',
                      'Native Audio-Visual Alignment for Generation',
                      'DSpark: Confidence-Scheduled Speculative Decoding with Semi-Autoregressive Generation'):
            self.assertIsNotNone(crawler.TERMS.search(title),title)

    def test_qwen4_35b_exact_origin(self):
        vendor,owner,family='阿里巴巴','Qwen','qwen4_35_original'
        target='Qwen4-35B-A3B'
        ids=[owner+'/'+target,owner+'/'+target+'-FP8',owner+'/'+target+'-GGUF',
             owner+'/Qwen4-Max','mirror/'+target]
        rows=[{'id': k,'createdAt':'2026-12-04T00:00:00Z'} for k in ids]
        self.assertIn((vendor,owner,family),crawler.ACCOUNTS)
        self.assertEqual([r['title'] for r in crawler.select_models(
            rows,vendor,owner,family,NOW)],[target])

    def test_hy4_flagship_selects_only_exact_release(self):
        vendor,owner,family='腾讯','tencent','hy4_flagship_original'
        ids=[owner+'/'+k for k in ['Hy4','Hy4-preview','Hy4-base','Hy4-FP8','Hy4-flash']]
        ids.append('mirror/Hy4')
        rows=[{'id': k,'createdAt':'2026-11-20T00:00:00Z'} for k in ids]
        self.assertIn((vendor,owner,family),crawler.ACCOUNTS)
        self.assertEqual([r['title'] for r in crawler.select_models(
            rows,vendor,owner,family,NOW)],['Hy4'])

    def test_hy4_flash_exact_original_excludes_siblings(self):
        vendor,owner,family='腾讯','tencent','hy4_flash_original'
        names=['Hy4-flash','Hy4-flash-base','Hy4-flash-FP8','Hy4-flash-DFly2-B6','Hy4-flash-GGUF']
        ids=[*[owner+'/'+n for n in names],'mirror/Hy4-flash','AngelSlim/Hy4-flash-DFly2-B6']
        cards=[{'id': k,'createdAt':'2026-11-20T00:00:00Z'} for k in ids]
        self.assertIn((vendor,owner,family),crawler.ACCOUNTS)
        self.assertEqual([x['title'] for x in crawler.select_models(
            cards,vendor,owner,family,NOW)],names[:1])

    def test_dfly2_original_adopted_drafter(self):
        vendor,owner,family='腾讯','AngelSlim','dfly2_original'
        names=['Hy4-flash-DFly2-B6','Hy4-flash-DFly2-B6-GGUF','DeepSeek-V4.1-Flash-DFly2-B6']
        cards=[{'id': k,'createdAt':'2026-11-20T00:00:00Z'} for k in
               [*[owner+'/'+n for n in names],'mirror/'+names[0]]]
        self.assertIn((vendor,owner,family),crawler.ACCOUNTS)
        self.assertEqual([x['title'] for x in crawler.select_models(
            cards,vendor,owner,family,NOW)],names[:1])
        self.assertIsNotNone(crawler.TERMS.search('DFly2: Turbocharging Long-Context'))
        self.assertIsNone(crawler.TERMS.search('DFly20: Turbocharging Long-Context'))

    def test_pacore_and_open_vision_reasoner_release_sources(self):
        for owner,family,name,extras in [
            ('stepfun-ai','pacore_original','PaCoRe-8B',['PaCoRe-8B-GGUF','PaCoRe-8B-Adapter']),
            ('Kangheng','ovr_original','OVR-7B-RL',['OVR-7B-ColdStart','OVR-7B-RL-FP8']),
        ]:
            cards=[{'id': k,'createdAt':'2026-11-20T00:00:00Z'} for k in
                   [*[owner+'/'+n for n in [name,*extras]],'mirror/'+name]]
            self.assertIn(('阶跃星辰',owner,family),crawler.ACCOUNTS)
            self.assertEqual([x['title'] for x in crawler.select_models(
                cards,'阶跃星辰',owner,family,NOW)],[name])
        self.assertIsNotNone(crawler.TERMS.search('PaCoRe: Learning to Scale Test-Time Compute'))
        self.assertIsNotNone(crawler.TERMS.search('Open Vision Reasoner: Transferring Linguistic Cognitive Behavior'))
        self.assertIsNone(crawler.TERMS.search('PaCoRe-8B-GGUF: Learning to Scale Test-Time Compute'))

    def test_mt_forcing_and_step3_vl_canonical_sources(self):
        for vendor, owner, family, name, extras in [
            ('商汤','sensenova','mt_forcing_original','MT-Forcing',['MT-Forcing-Prompt-Enhancer','MT-Forcing-GGUF']),
            ('阶跃星辰','stepfun-ai','step3_vl_original','Step3-VL-10B',['Step3-VL-10B-FP8','Step3-VL-10B-GGUF','Step3-VL-12B']),
        ]:
            cards=[{'id': k,'createdAt':'2026-11-20T00:00:00Z'} for k in
                   [*[owner+'/'+n for n in [name,*extras]],'mirror/'+name]]
            self.assertIn((vendor,owner,family),crawler.ACCOUNTS)
            self.assertEqual([x['title'] for x in crawler.select_models(
                cards,vendor,owner,family,NOW)],[name])
        self.assertIsNotNone(crawler.TERMS.search('MT Forcing: Towards Stable and Consistent Multi-Turn Image Editing'))
        self.assertIsNotNone(crawler.TERMS.search('STEP3-VL-10B Technical Report'))
        self.assertIsNone(crawler.TERMS.search('MT-Forcing-GGUF: Towards Stable and Consistent'))

    def test_qianfan_and_tailsteer_canonical_model_sources(self):
        for vendor, owner, family, name, exclusions in [
            ('百度','baidu','qianfan_vl_original','Qianfan-VL-3B',['Qianfan-VL-8B','Qianfan-VL-70B']),
            ('百度','baidu','qianfan_ocr_original','Qianfan-OCR',['Qianfan-OCR-v2','Qianfan-OCR-Adapter']),
            ('商汤','sensenova','tailsteer_original','SenseNova-U1.5-8B-MoT-TailSteer',
             ['SenseNova-U1.5-8B-MoT','SenseNova-U1.5-8B-MoT-TailSteer-LoRA']),
        ]:
            self.assertIn((vendor,owner,family),crawler.ACCOUNTS)
            cards=[{'id': k,'createdAt':'2026-11-20T00:00:00Z'} for k in
                   [*[owner+'/'+n for n in [name,name+'-GGUF',*exclusions]],'mirror/'+name]]
            self.assertEqual([x['title'] for x in crawler.select_models(
                cards,vendor,owner,family,NOW)],[name])
        for title in ('Qianfan-VL: Domain-Enhanced Universal Vision-Language Models',
                      'Qianfan-OCR: A Unified End-to-End Model for Document Intelligence',
                      'TailSteer: Trajectory-Tail Steering for Drift-Resistant Multi-turn Image Editing'):
            self.assertIsNotNone(crawler.TERMS.search(title),title)
        self.assertIsNone(crawler.TERMS.search('TailSteer-GGUF: Trajectory-Tail Steering'))
        self.assertIsNone(crawler.TERMS.search('Qianfan-OCR-v2: A Unified End-to-End Model'))

    def test_spark_wan_and_ernie_image_model_sources(self):
        for vendor, owner, family, name, other in [
            ('阿里巴巴','alibabagroup','spark_wan_original','SparkWan2.1-T2V-14B-720P-0.97Sparsity','SparkStreamer-H3-33B-158F-4Step-FP8'),
            ('百度','baidu','ernie_image_original','ERNIE-Image','ERNIE-Image-Turbo'),
        ]:
            self.assertIn((vendor,owner,family),crawler.ACCOUNTS)
            cards=[{'id': k,'createdAt':'2026-11-20T00:00:00Z'} for k in
                   [owner+'/'+name,owner+'/'+name+'-GGUF',owner+'/'+other,'mirror/'+name]]
            self.assertEqual([x['title'] for x in crawler.select_models(
                cards,vendor,owner,family,NOW)],[name])
        for title in ('SparkDiffusion: Mitigating the High-Sparsity Trap', 'RoLA: Rotary-Positioned Low-Rank',
                      'CrossDistill: Balancing Quality and Diversity', 'ERNIE-Image Technical Report'):
            self.assertIsNotNone(crawler.TERMS.search(title),title)

    def test_tencent_arc_full_composer_family(self):
        names=['CubeComposer','NVComposer','GenCompositor']
        cards=[{'id': owner+'/'+name, 'createdAt':'2026-11-20T00:00:00Z'}
               for owner,name in [('TencentARC',n) for n in names+[
                   'CubeComposer-GGUF','GenCompositor-v2','ToonComposer','NVComposer-mirror']]
               +[('other','CubeComposer')]]
        for name in names:
            family=name.lower()+'_original'
            self.assertIn(('腾讯','TencentARC',family),crawler.ACCOUNTS)
            self.assertEqual([x['title'] for x in crawler.select_models(
                cards,'腾讯','TencentARC',family,NOW)],[name])
        for title in ('CubeComposer: Spatio-Temporal Autoregressive 4K',
                      'NVComposer: Boosting Generative Novel View Synthesis',
                      'GenCompositor: Generative Video Compositing'):
            self.assertIsNotNone(crawler.TERMS.search(title),title)
        for title in ('CubeComposer-GGUF: Spatio-Temporal Autoregressive 4K',
                      'NVComposerV2: Boosting Generative Novel View Synthesis',
                      'GenCompositor2: Generative Video Compositing'):
            self.assertIsNone(crawler.TERMS.search(title),title)

    def test_sgf_and_edenlive_report_titles(self):
        for title in ('SGF+: Decoupling Gradient Flows for Autoregressive Video Generation',
                      'Self Gradient Forcing: Native Long Video Extrapolation',
                      'EdenLive: Real-Time Generative Rendering from Any Visual Reference'):
            self.assertIsNotNone(crawler.TERMS.search(title),title)
        for title in ('SGF++: Decoupling Gradient Flows', 'SGF: Decoupling Gradient Flows',
                      'Self Gradient Forcing benchmark', 'EdenLive-Quant: Real-Time Generative Rendering'):
            self.assertIsNone(crawler.TERMS.search(title),title)

    def test_edenlive_only_in_vast_official_namespace(self):
        family='vast_edenlive_original'
        self.assertIn(('VAST','VAST-AI',family),crawler.ACCOUNTS)
        ids=['VAST-AI/EdenLive','mirror/EdenLive','VAST-AI/EdenLive-GGUF','VAST-AI/EdenLive2']
        cards=[{'id': n,'createdAt':'2026-11-20T00:00:00Z'} for n in ids]
        self.assertEqual([x['title'] for x in crawler.select_models(
            cards, 'VAST', 'VAST-AI', family, NOW)],['EdenLive'])

    def test_telechat_videoar_and_jd_report_boundaries(self):
        for title in ('TeleChat Technical Report', 'VideoAR: Autoregressive Video Generation',
                      'JoyAI-Retail-VL: E-Commerce Native'):
            self.assertIsNotNone(crawler.TERMS.search(title),title)
        for title in ('TeleChat notes', 'VideoAR-Mirror', 'JoyAI-Retail-VL2 rumour'):
            self.assertIsNone(crawler.TERMS.search(title),title)

    def test_joint_xpeng_and_baidu_titles_are_exact(self):
        for title in ('Eureka-Audio: Triggering', 'MoE Adapter for Large Audio Language Models',
                      'GroundingPI: A Grounding', 'GroundAnything: Reconciling',
                      'ZoomLynx: Learning', 'CodingDINO: Learning'):
            self.assertIsNotNone(crawler.TERMS.search(title),title)
        for title in ('Eureka-Audio2', 'MoE Adapter for chemical modeling',
                      'GroundingPI2', 'GroundAnything-Eval', 'ZoomLynx2', 'CodingDino-Mirror'):
            self.assertIsNone(crawler.TERMS.search(title),title)

    def test_baidu_document_parser_exact_routes(self):
        family='baidu_docparse_original'
        self.assertIn(family,crawler.MODEL_CARD_ONLY)
        for account,name in [('baidu','Unlimited-OCR-2'),('PaddlePaddle','HPD-Parsing')]:
            self.assertIn(('百度',account,family),crawler.ACCOUNTS)
            cards=[{'id':owner+'/'+n,'createdAt':'2026-11-20T00:00:00Z'}
                   for owner,n in [(account,name),(account,name+'-GGUF'),(account,name+'2'),('mirror',name)]]
            self.assertEqual([x['title'] for x in crawler.select_models(cards,'百度',account,family,NOW)],[name])
        for title in ('Unlimited OCR Works 2', 'HPD-Parsing: Hierarchical', 'P-MTP: Efficient Document Parsing'):
            self.assertIsNotNone(crawler.TERMS.search(title),title)
        for title in ('Unlimited OCR Works 20', 'HPD-Parsing-Eval', 'P-MTP: Unrelated'):
            self.assertIsNone(crawler.TERMS.search(title),title)

    def test_amphion_and_ant_exact_card_routes(self):
        for vendor,owner,family,names in [
            ('Amphion','AmphionLive','amphionlive_original',['AmphionLive-1.0-9B']),
            ('蚂蚁 inclusionAI','inclusionAI','ant_zwz_sante_original',['ZwZ2-4B','LingSante-3.1-flash']),
        ]:
            self.assertIn((vendor,owner,family),crawler.ACCOUNTS)
            self.assertIn(family,crawler.MODEL_CARD_ONLY)
            entries=[{'id': acct+'/'+n,'createdAt':'2026-11-20T00:00:00Z'}
                     for name in names for acct,n in [(owner,name),(owner,name+'-GGUF'),(owner,name+'2'),('mirror',name)]]
            self.assertCountEqual([r['title'] for r in crawler.select_models(entries,vendor,owner,family,NOW)],names)
        for title in ('AmphionLive: An Open-Source', 'Zooming without Zooming v2: From Seeing',
                      'LingSante-3.1-flash: Pushing', 'Realtime-Venus: A full-duplex'):
            self.assertIsNotNone(crawler.TERMS.search(title),title)
        for title in ('AmphionLive2 rumor', 'Zooming without Zooming v20', 'LingSante-3.1-flash2', 'Realtime-Venus-Harness only'):
            self.assertIsNone(crawler.TERMS.search(title),title)

    def test_tele_robotics_routes_and_title_boundaries(self):
        route=('中国电信','TeleEmbodied','tele_robotics_original')
        self.assertIn(route,crawler.ACCOUNTS)
        self.assertIn(route[2],crawler.MODEL_CARD_ONLY)
        for name in ('SMART-VLA','PRTS-4B','ALMI-trans','AssemLM-V1'):
            rows=[{'id': owner+'/'+n, 'createdAt': '2026-11-20T00:00:00Z'}
                  for owner,n in [(route[1],name),(route[1],name+'-GGUF'),
                                  (route[1],name+'2'),('mirror',name)]]
            self.assertEqual([r['title'] for r in crawler.select_models(rows,*route,NOW)],[name])
        for title in ('SMART: Zero-Shot Sim-to-Real', 'PRTS: A Primitive Reasoning',
                      'Adversarial Locomotion and Motion Imitation',
                      'TimeChat-Online: 80%', 'R1-Reward: Training', 'AssemLM: Spatial Reasoning'):
            self.assertIsNotNone(crawler.TERMS.search(title),title)
        for title in ('Smart robotics', 'PRTS notes', 'TimeChat-Online-Mirror', 'R1-Reward2', 'AssemLM: Diary'):
            self.assertIsNone(crawler.TERMS.search(title),title)

    def test_canonical_keye_research_releases_and_title_boundaries(self):
        for title in ('VideoTemp-o3: Harmonizing', 'Thyme: Think Beyond Images', 'LightGTS: A Forecasting Model', 'ROSE: Register Assisted General Time Series Forecasting', 'Spark-Audio 1.0'):
            self.assertIsNotNone(crawler.TERMS.search(title), title)
        for title in ('VideoTemp-o30', 'Thyme grows here', 'A rose in bloom', 'LightGTS-Cov', 'Spark-Audio 1.01'):
            self.assertIsNone(crawler.TERMS.search(title), title)
        route=('快手','Kling-Keye-Official','keye_video_reasoning_original')
        self.assertIn(route,crawler.ACCOUNTS)
        names=[(route[1],n) for n in ('VideoTemp-o3','Thyme-RL','Thyme-SFT','Thyme-RL-GGUF','VideoTemp-o30','VideoRover')]
        names.append(('mirror','VideoTemp-o3'))
        entries=[{'id':owner+'/'+name,'createdAt':'2026-11-20T00:00:00Z'} for owner,name in names]
        self.assertCountEqual([r['title'] for r in crawler.select_models(entries,*route,NOW)],['VideoTemp-o3','Thyme-RL'])

    def test_keye_canonical_and_sparkaudio_routes(self):
        for title in ('Keye-VL-2.0 system', 'Spark-TTS: Text-to-Speech', 'Xiaomi-TabLDM: Table', 'OneLatent: Foundation Recommendation', 'C2T: A Classifier-Based Tree Construction'):
            self.assertIsNotNone(crawler.TERMS.search(title), title)
        for title in ('Keye-VL-2.01 notes', 'SparkAudio notes', 'generic C2T factors'):
            self.assertIsNone(crawler.TERMS.search(title), title)
        for vendor,owner,family,exact,other in [
            ('快手','Kling-Keye-Official','keye_vl2_original','Keye-VL-2.0-30B-A3B','KeyeOmni'),
            ('出门问问','SparkAudio','spark_tts_original','Spark-TTS-0.5B','Spark-Audio-1.0'),
        ]:
            route=(vendor,owner,family)
            self.assertIn(route,crawler.ACCOUNTS)
            entries=[{'id':a+'/'+name,'createdAt':'2026-11-22T00:00:00Z'} for a,name in
                     [(owner,exact),(owner,exact+'-GGUF'),(owner,exact+'-Eval'),(owner,other),('mirror',exact)]]
            self.assertEqual([row['title'] for row in crawler.select_models(entries,*route,NOW)],[exact])

    def test_robotics_and_video_joint_discovery(self):
        for title in ('Meituan-Robotics-0: A Vision-Language-Action Foundation Model', 'Foley-Omni: Audio', 'AnyTalker: Talking Videos'):
            self.assertIsNotNone(crawler.TERMS.search(title), title)
        for title in ('Meituan-Robotics-01', 'AnyTalker2', 'Omni Foley'):
            self.assertIsNone(crawler.TERMS.search(title), title)
        for vendor,owner,family,name in [
            ('美团','MeituanRobotics','meituan_robotics0_original','Meituan-Robotics-0'),
            ('快手','OpenOneRec','kelix_aedit_original','Kelix-AEDIT'),
        ]:
            route=(vendor,owner,family)
            self.assertIn(route,crawler.ACCOUNTS)
            candidates=[(owner,name),(owner,name+'-gguf'),(owner,name+'1'),(owner,name+'-eval'),('mirror',name)]
            cards=[{'id':a+'/'+n,'createdAt':'2026-11-22T00:00:00Z'} for a,n in candidates]
            self.assertEqual([row['title'] for row in crawler.select_models(cards,*route,NOW)],[name])

    def test_recommendation_audio_and_video_exact_official_routes(self):
        for title in ('Dasheng AudioGen: A Unified Model', 'OmniShotCut: Holistic', 'DreamX-Creator 1.0'):
            self.assertIsNotNone(crawler.TERMS.search(title), title)
        self.assertIsNone(crawler.TERMS.search('KSA in a case study'))
        for vendor, owner, family, originals in [
            ('快手', 'OpenOneRec', 'onereason_original', ['OneReason-8B-pretrain-competition']),
            ('快手', 'OpenOneRec', 'ksa_original', ['KSA-1.9B-base', 'KSA-4B-base']),
            ('快手', 'OpenOneRec', 'ksa_v2_original', ['KSA-V2-1.9B-base', 'KSA-V2-4B-base']),
            ('小米', 'mispeech', 'dasheng_audiogen_original', ['Dasheng-AudioGen']),
            ('高德', 'GD-ML', 'dreamx_creator_original', ['DreamX-Creator']),
        ]:
            route=(vendor,owner,family)
            self.assertIn(route,crawler.ACCOUNTS)
            names=originals + [n + s for n in originals for s in ('-GGUF','-Eval','2')]
            cards=[{'id':account+'/'+n,'createdAt':'2026-11-22T00:00:00Z'}
                   for account,n in [(owner,n) for n in names]+[('mirror',n) for n in originals]]
            self.assertCountEqual([row['title'] for row in crawler.select_models(cards,*route,NOW)],originals)

    def test_telco_speech_models_and_adopted_method_discovery(self):
        for title in ('Xing-Audio4.0-ASR Technical Report', 'Kling-MotionControl: video', 'Domino: Decoupling Causal Modeling'):
            self.assertIsNotNone(crawler.TERMS.search(title),title)
        self.assertIsNone(crawler.TERMS.search('A domino graph'))
        route=('中国电信','XingChen-AGI','xing_audio_tools_original')
        self.assertIn(route,crawler.ACCOUNTS)
        originals=['Xing-Audio-RealJudge','Xing-Audio-UniFE']
        cards=[{'id':owner+'/'+name,'createdAt':'2026-11-22T00:00:00Z'}
               for owner,name in [('XingChen-AGI',name) for name in originals+
               ['Xing-Audio-RealJudge-GGUF','Xing-Audio-UniFE2','Xing-Audio-UniFE-Eval']]+[('mirror',originals[0])]]
        self.assertCountEqual([r['title'] for r in crawler.select_models(cards,*route,NOW)],originals)

    def test_xing_kat_and_audiodit2_official_model_cards(self):
        for title in ('KAT-V1: Kwai', 'HiPO: Hybrid Policy Optimization','Xing-Audio: Telecom','LongCat-AudioDiT2: Audio generation'):
            self.assertIsNotNone(crawler.TERMS.search(title),title)
        self.assertIsNone(crawler.TERMS.search('hipo inventory'))
        for vendor, owner, family, exact, rejected in [
            ('快手','Kwaipilot','kat_v1_original',['KAT-V1-40B'],['KAT-V1-40B-GGUF','KAT-V1-40B-Eval','KAT-V1-400B']),
            ('快手','Kwaipilot','kat_hipo_original',['HiPO-8B'],['HiPO-8B-AWQ','HiPO-1.7B','HiPO-8B-Rerun']),
            ('中国电信','XingChen-AGI','xing_audio_asr_original',['Xing-Audio-DialectASR','Xing-Audio-NVVASR'],
             ['Xing-Audio-NVVASR-Eval','Xing-Audio-DialectLID','Xing-Audio-NVVASR-GGUF']),
            ('美团','meituan-longcat','longcat_audiodit2_original',['LongCat-AudioDiT2-AR-2.5B','LongCat-AudioDiT2-NAR-3.5B'],
             ['LongCat-AudioDiT2-AR-2.5B-GGUF','LongCat-AudioDiT2-NAR-2.5B','LongCat-AudioDiT2-AR-2.5B-Eval']),
        ]:
            self.assertIn((vendor,owner,family),crawler.ACCOUNTS)
            cards=[{'id':o+'/'+n,'createdAt':'2026-11-22T00:00:00Z'}
                   for o,n in [(owner,n) for n in exact+rejected]+[('mirror',exact[0])]]
            self.assertCountEqual([r['title'] for r in crawler.select_models(cards,vendor,owner,family,NOW)],exact)
        cards=[{'id':'Kwaipilot/KAT-V1-40B'+suffix,'createdAt':'2026-11-22T00:00:00Z'} for suffix in ('','-Eval')]
        self.assertEqual(crawler.select_models(cards,'快手','Kwaipilot','kat',NOW),[])

    def test_hyeeg_uses_native_asset_upload_date(self):
        repo='Tencent-Hunyuan/Hyra-results'
        url='https://github.com/'+repo+'/releases/tag/hyeeg-weights'
        a=dict(name='hyeeg-base.safetensors',size=38113768,state='uploaded',created_at='2026-11-28T14:07:58Z')
        r=dict(name='HyEEG weights',tag_name='hyeeg-weights',html_url=url,assets=[a])
        self.assertEqual([x['date'] for x in crawler.select_releases([r],'腾讯',repo,NOW)],['2026-11-28'])
        for bad in [{**a,'name':'SHA256SUMS.txt'},{**a,'name':'hyeeg-base-fp8.safetensors'},{**a,'state':'new'}]:
            self.assertEqual(crawler.select_releases([{**r,'assets':[bad]}],'腾讯',repo,NOW),[])

    def test_hypde_release_requires_original_uploaded_asset(self):
        import refresh
        from datetime import datetime, timezone
        repo='Tencent-Hunyuan/Hyra-results'
        url='https://github.com/'+repo+'/releases/tag/hypde-weights'
        now=datetime(2026,12,15,tzinfo=timezone.utc)
        a=dict(name='model.safetensors',size=1293902212,state='uploaded',created_at='2026-11-05T06:43:00Z')
        r=dict(name='HyPDE weights',tag_name='hypde-weights',html_url=url,assets=[a])
        self.assertEqual([x['date'] for x in refresh.select_releases([r],'腾讯',repo,now)],['2026-11-05'])
        for bad in [{**a,'name':'model-fp8.safetensors'},{**a,'state':'new'},{**a,'size':0}]:
            self.assertEqual(refresh.select_releases([{**r,'assets':[bad]}],'腾讯',repo,now),[])

    def test_lewam_vgr_and_hyff_discovery_are_source_scoped(self):
        for title in ('LeWAM: Latent evolving World Action Model','VGR-Searcher: Enhancing Visually Grounded Reasoning','HyFF: Atomic Foundation Models'):
            self.assertIsNotNone(crawler.TERMS.search(title),title)
        for title in ('VGR-Searcher-GGUF','LeWAM-Finetuned','myhyff experiment'):
            self.assertIsNone(crawler.TERMS.search(title),title)
        for vendor, owner, family, exact, rejected in [
            ('百度','XuejiFang','lewam_original','LeWAM',['LeWAM-Eval','LeWAM-GGUF','LeWAM2']),
            ('美团','meituan-longcat','vgr_searcher_original','VGR-Searcher-9B',['VGR-Searcher-9B-SFT','VGR-Searcher-9B-GGUF','VGR-Searcher-8B']),
        ]:
            self.assertIn((vendor,owner,family),crawler.ACCOUNTS)
            cards=[{'id':o+'/'+n,'createdAt':'2026-11-22T00:00:00Z'}
                   for o,n in [(owner,n) for n in [exact]+rejected]+[('mirror',exact)]]
            self.assertEqual([r['title'] for r in crawler.select_models(cards,vendor,owner,family,NOW)],[exact])
        repo='Tencent-Hunyuan/Hyra-results'
        self.assertIn(('腾讯',repo),crawler.GITHUB_REPOS)
        url='https://github.com/'+repo+'/releases/tag/'
        original=dict(name='hyff-mat-pro-weights.safetensors',size=97495524,state='uploaded',created_at='2026-11-22T06:37:07Z')
        entry=dict(tag_name='hyff-v0.2.0',html_url=url+'hyff-v0.2.0',name='HyFF weights',published_at='2026-01-02T14:30:56Z',assets=[original])
        self.assertEqual([r['date'] for r in crawler.select_releases([entry],'腾讯',repo,NOW)],['2026-11-22'])
        excluded=[
            {**entry,'tag_name':'hyproof-v0.2.0','html_url':url+'hyproof-v0.2.0'},
            {**entry,'assets':[{**original,'name':'hyff-mat-pro-gguf.safetensors'}]},
            {**entry,'assets':[{**original,'size':0}]},
            {**entry,'assets':[{**original,'state':'new'}]},
        ]
        self.assertEqual(crawler.select_releases(excluded,'腾讯',repo,NOW),[])

    def test_sjtu_world_actions_and_xiaomi_xr1_sources(self):
        for title in ('AHA-WAM:Asynchronous Horizon', 'WAVE-0: Bridging VLA Policies', 'Xiaomi-Robotics-1: Scaling'):
            self.assertIsNotNone(crawler.TERMS.search(title), title)
        for title in ('vino regions', 'Tropical wave', 'WAVE-0-GGUF', 'Xiaomi-Robotics-11'):
            self.assertIsNone(crawler.TERMS.search(title), title)
        for vendor, owner, family, exact, rejected in [
            ('百度','SereneC','aha_wam_original','AHA-WAM-RoboTwin2.0',['AHA-WAM-RoboTwin2.0-Eval','Fast-WAM-RoboTwin2.0']),
            ('百度','KiyotakaWang','wave0_original','WAVE-0-LIBERO',['WAVE-0-LIBERO-GGUF','WAVE-0-LIBERO2']),
            ('小米','XiaomiRobotics','xiaomi_xr1_original','Xiaomi-Robotics-1-5B',['Xiaomi-Robotics-1-5B-INT8','Xiaomi-Robotics-1-5B2','Xiaomi-Robotics-U1']),
            ('快手','SOTAMak1r','vino_original','VINO-weight',['VINO-weight-Bench','VINO-weights','VINO']),
        ]:
            self.assertIn((vendor,owner,family),crawler.ACCOUNTS)
            cards=[{'id':o+'/'+n,'createdAt':'2026-11-22T00:00:00Z'}
                   for o,n in [(owner,n) for n in [exact]+rejected]+[('mirror',exact)]]
            self.assertEqual([r['title'] for r in crawler.select_models(cards,vendor,owner,family,NOW)],[exact])

    def test_bridge_ervla_and_confucius_original_sources(self):
        for title in ('BridgeVLA: Input-Output Alignment', 'BridgeVLA++: 3D Manipulation', 'ERVLA: Embodied Reasoning', 'Confucius4-R2T2: ASR'):
            self.assertIsNotNone(crawler.TERMS.search(title), title)
        for title in ('superbridgevla snapshot', 'BridgeVLA++-GGUF archive', 'evaluate BridgeVLA-v3', 'a pretrain recipe'):
            self.assertIsNone(crawler.TERMS.search(title), title)
        for vendor, owner, family, original, rejected in [
            ('网易有道','netease-youdao','confucius_r2t2_original','Confucius4-R2T2',['Confucius4-R2T2-GGUF','Confucius4-R2T2-Test','Confucius4']),
            ('小米','ERVLA','ervla_original','pretrain',['liberoplus','vlabench','pretrain-GGUF','pretrainv2']),
        ]:
            self.assertIn((vendor,owner,family),crawler.ACCOUNTS)
            cards=[{'id':o+'/'+n,'createdAt':'2026-11-22T00:00:00Z'}
                   for o,n in [(owner,n) for n in [original]+rejected]+[('mirror',original)]]
            self.assertEqual([r['title'] for r in crawler.select_models(cards,vendor,owner,family,NOW)], [original])

    def test_automotive_original_model_cards(self):
        for phrase in ('SimScale', 'ReSim', 'BeyondDrive', 'MeanFuser', 'DriveMoE'):
            self.assertIsNotNone(crawler.TERMS.search(phrase + ': system'), phrase)
        self.assertIsNone(crawler.TERMS.search('foresimulated evaluation'))
        self.assertIsNone(crawler.TERMS.search('universe observations with hermes'))
        self.assertIsNone(crawler.TERMS.search('Nexus, FVQ and Mundo observations'))
        self.assertIsNotNone(crawler.TERMS.search('dNaViT: Discrete Codes'))
        self.assertIsNone(crawler.TERMS.search('evaluate an MSVAE or MeanVC baseline'))
        self.assertIsNone(crawler.TERMS.search('wadi erosion satellite record'))
        self.assertIsNone(crawler.TERMS.search('the visual aura of the recording'))
        for vendor, owner, family, originals, rejected in [
            ('小米','sharinka0715','xwam_original',['X-WAM-checkpoints'],['X-WAM','X-WAM-checkpoints-FP8','X-WAM-checkpoints-Eval']),
            ('小米','QiweiLi','crosswam_original',['CrossWAM'],['CrossWAM-Finetune','CrossWAM-Eval','CrossWAM2']),
            ('华为','aurateam','aura_original',['AURA','AURA_2'],['AURA_2-AWQ','AURA_2-Eval','AURA-Pro','AURA_20']),
        ]:
            self.assertIn((vendor,owner,family),crawler.ACCOUNTS)
            cards=[{'id':o+'/'+n,'createdAt':'2026-11-22T00:00:00Z'}
                   for o,n in [(owner,n) for n in originals+rejected]+[('mirror',originals[0])]]
            self.assertCountEqual([r['title'] for r in crawler.select_models(cards,vendor,owner,family,NOW)],originals)

        self.assertIsNotNone(crawler.TERMS.search('RotVLA: Rotational Latent Action'))
        for vendor, owner, family, originals, rejected in [
            ('小米','QiweiLi','rotvla_original',['RotVLA'],['RotVLA-Finetune','RotVLA-INT8','RotVLA2']),
            ('百度','gudaochangsheng','wadi_original',['WaDi'],['WaDi-Image','WaDi-Video','WaDi-GGUF']),
            ('腾讯','tencent','wemm_omni_original',['WeMM-Embedding-Omni-0.9B','WeMM-Embedding-Omni-35B-A3B'],
             ['WeMM-Embedding-2B','WeMM-Video-2B','WeMM-Embedding-Omni-9B-GGUF','WeMM-Embedding-Omni-3B-Eval','WeMM-Embedding-Omni-35B-A3B-Preview']),
        ]:
            self.assertIn((vendor,owner,family),crawler.ACCOUNTS)
            cards=[{'id':o+'/'+n,'createdAt':'2026-11-22T00:00:00Z'}
                   for o,n in [(owner,n) for n in originals+rejected]+[('mirror',originals[0])]]
            self.assertCountEqual([r['title'] for r in crawler.select_models(cards,vendor,owner,family,NOW)],originals)
        for n in ('3B','5B','9B'):
            name='WeMM-Embedding-Omni-'+n
            self.assertEqual([r['title'] for r in crawler.select_models(
                [{'id':'tencent/'+name,'createdAt':'2026-11-22T00:00:00Z'}],
                '腾讯','tencent','wemm_omni_original',NOW)], [name])

        for vendor, owner, family, originals, rejected in [
            ('ASLP','ASLP-lab','meanvc_original',['MeanVC','MeanVC2'],
             ['MeanVC2-GGUF','MeanVC-Eval','MeanVC3','MeanVC2.0']),
            ('ASLP','ASLP-lab','msvae_original',['MSVAE'],
             ['MSVAE-GGUF','MSVAE-Stage1','MSVAE-Eval','MSVAE2']),
            ('Soul App','ASLP-lab','sembridge_original',['SemBridge'],
             ['SemBridge-GGUF','SemBridge2','SemBridge-AudioVAE','SemBridge-Eval']),
            ('蚂蚁 inclusionAI','inclusionAI','ant_duo_original',['Duo-1.0-causal-base','Duo-1.2-causal-base'],
             ['Duo-1.0-distill','Duo-1.0-distill-quant','Duo-2.0-causal-base']),
            ('蚂蚁 inclusionAI','inclusionAI','ant_video_original',['invoker-render-1.0','ZoomGain-9B'],
             ['Invoker-Render-1.0-GGUF','ZoomGain-9B-Eval','Duo-1.0-causal-base']),
            ('腾讯','yhaha','grow_wavcube_original',['GROW','WavCube'],
             ['GROW-GGUF','GROW-Code','WavCube-Eval','WavCube2']),
            ('X-LANCE','QingyuLiu1','clf5_v1_original',['Cross-Lingual_F5-TTS'],
             ['Cross-Lingual_F5-TTS_2','Cross-Lingual_F5-TTS-GGUF','Cross-Lingual_F5-TTS-Eval','F5-TTS']),
            ('X-LANCE','QingyuLiu1','clf5_v2_original',['Cross-Lingual_F5-TTS_2'],
             ['Cross-Lingual_F5-TTS_2-Eval','Cross-Lingual_F5-TTS_2-GGUF','Cross-Lingual_F5-TTS','X-Voice']),
            ('OpenDFM','OpenDFM','chemdfm_r_original',['ChemDFM-R-14B'],
             ['ChemDFM-R-14B-GGUF','ChemDFM-v2.0-14B','ChemDFM-R-Eval','MatVerse-1.0']),
            ('上海人工智能实验室','OpenDFM','matverse_original',['MatVerse-1.0'],
             ['MatVerse-1.0-GGUF','MatVerse-1.0-Eval','MatVerse-1.01','Intern-S2-Preview']),
            ('X-LANCE','XRXRX','xvoice_original',['X-Voice'],
             ['X-Voice-Stage2','X-Voice-GGUF','X-Voice-Eval','X-Voice2']),
            ('快手','SWivid','habibi_original',['Habibi-TTS'],
             ['Habibi-TTS-GGUF','Habibi-TTS-Eval','Habibi-TTS-AR','Habibi-ASR']),
            ('Soul App','Soul-AILab','soul_sac_original',['SAC-16k-37_5Hz'],
             ['SAC-16k-62_5Hz','SAC-16k-37_5Hz-INT8','GLM-4-Voice-Tokenizer','SAC-Eval']),
            ('腾讯','tencent','hy_embodied_original',['HY-Embodied-0.5','Hy-Embodied-0.5-VLA-UMI'],
             ['HY-Embodied-0.5-GGUF','Hy-Embodied-0.5-VLA-RoboTwin','Hy-Embodied-0.55',
              'Hy-Embodied-VLM-1.0-Eval','Hy-Embodied-Apexio-1.0-m-hy05','Hy-Embodied-0.5-VLA-UMI-INT8']),
            ('腾讯','tencent','hy_embodied_original',['Hy-Embodied-VLM-1.0'],
             ['Hy-Embodied-VLM-1.0-INT8','Hy-Embodied-VLM-1.01','Hy-Embodied-VLM-1.0-AWQ']),
            ('腾讯','tencent','apexio_original',['Hy-Embodied-Apexio-1.0-m-hy05'],
             ['Hy-Embodied-Apexio-1.0-m-hy05-RoboTwin','Hy-Embodied-Apexio-1.0-s-hy05','Hy-Embodied-Apexio-1.0-m-hy05-GGUF']),
            ('ObjectEye','JettZhou','physvlm_original',['PhysVLM-Qwen2.5-3B'],
             ['PhysVLM-AVR','PhysVLM-Qwen2.5-3B-Eval','PhysVLM-Qwen2.5-3B-GGUF']),
            ('快手','KlingTeam','memflow_original',['MemFlow'],['MemFlow-LoRA','MemFlow-GGUF','Self-Forcing']),
            ('快手','KlingTeam','timeple_original',['TimePLE'],['TimePLE-GGUF','TimePLE-Eval']),
            ('X Square Robot','x-square-robot','wall_oss_05',['wall-oss-0.5'],
             ['wall-oss-0.5-quantized','wall-oss-0.51','wall-oss-1.0']),
            ('腾讯','yuyangalin','imagewam_original',['ImageWAM-FLUX.2-4B-LIBERO'],
             ['ImageWAM-FLUX.2-4B-LIBERO-GGUF','ImageWAM-FLUX.2-4B-RoboTwin']),
            ('腾讯','hetolin','posevla_original',['PoseVLA-stage1'],['PoseVLA-stage1-Eval','PoseVLA-stage2']),
            ('X Square Robot','x-square-robot','xtokenizer_original',['X-Tokenizer'],['X-Tokenizer-GGUF','X-Tokenizer-V2']),
            ('ACE Robotics','Luo-Yihang','mundo_original',['Mundo'],['Mundo-GGUF','Mundo-Eval']),
            ('ACE Robotics','ACERobotics','ace_original',['Kairos3.2-WAM-14B-Base','ACE-Brain-0.5-8B'],
             ['Kairos3.2-WAM-14B-Generalist','Kairos3.2-WAM-14B-Base-BF16','ACE-Brain-0.5-8B-GGUF','ACE-Brain-0.7']),
            ('ACE Robotics','ACERobotics','puffin_original',['Puffin-World'],['Puffin-World-Pro','Puffin-World-GGUF']),
            ('OpenDriveLab','OpenDriveLab-org','nexus_original',['Nexus'],['Nexus-v2','Nexus-Eval','Nex-N3']),
            ('美团','hustvl','fvq_original',['FVQ'],['FVQ-Eval','FVQ-8B']),
            ('美团','DAGroup-PKU','gstar_original',['G-star'],['G-star-Edit','G-star-GGUF']),
            ('OpenDriveLab','unknownuser6666','r2se_original',['R2SE_weights'],['R2SE_model','R2SE_weights-GGUF']),
            ('小米','ZhengYinan2001','hdp_original',['DP-VLA'],['DP-VLA-Eval','DP-VLA-AWQ']),
            ('AnyScale AI','rethinklab','drive_moe_original',['DriveMoE'],
             ['DriveMoE-GGUF','DriveMoE-Eval','DrivePi0']),
            ('小米','owl10','xiaomi_vla_original',['ReCogDrive-2B-RL','UniDriveVLA_Nusc_Base_Stage3'],
             ['ReCogDrive-VLM-2B','ReCogDrive-2B-RL-GGUF','UniDriveVLA_Nusc_Base_Stage3-Eval']),
            ('小米','tz2026','xiaomi_world_original',['DriveLaW','ReWorld'],['DriveLaW-Video','ReWorld-Act']),
            ('小米','mengmengliu1998','xiaomi_driveva_original',['DriveVA','UNIVERSE'],['DriveVA-GGUF','UNIVERSE-Eval']),
            ('Mach Drive','LMD0311','hermes_original',['HERMES'],['HERMES-AWQ','HERMESV2']),
            ('Afari Intelligent Drive','H-EmbodVis','hermes_plus_original',['HERMESV2'],['HERMESV2-GGUF','HERMES','SimWAM']),
        ]:
            self.assertIn((vendor,owner,family),crawler.ACCOUNTS)
            cards=[{'id':o+'/'+n,'createdAt':'2026-11-22T00:00:00Z'}
                   for o,n in [(owner,n) for n in originals+rejected]+[('mirror',originals[0])]]
            self.assertCountEqual([r['title'] for r in crawler.select_models(cards,vendor,owner,family,NOW)],originals)

    def test_webworld_pe_and_medbrain_originals(self):
        self.assertIsNone(crawler.TERMS.search('orion observations'))
        self.assertIsNone(crawler.TERMS.search('SAT in combinatorial optimization'))
        for vendor, owner, family, originals, rejected in [
            ('小米','poleyzdk','xiaomi_ev_original',['Orion','Minddrive'],
             ['Orion-GGUF','Minddrive-3B','Minddrive-Eval']),
            ('美团','zhihefang','meituan_luve_original',['LUVE'],['LUVE-4K','LUVE-Eval']),
            ('阿里 Qwen','Qwen','qwen_web_pe',['WebWorld-32B','Qwen-Image-2.1-PE-T2I'],
             ['WebWorld-14B','WebWorld-32B-AWQ','Qwen-Image-2.1-PE-T2I-GGUF','Qwen-Image-2.1']),
            ('上海人工智能实验室','axiong','pmc_llama',['PMC_LLaMA_13B'],
             ['PMC_LLaMA_13B-GGUF','PMC_LLaMA_13B-Eval']),
            ('上海人工智能实验室','chaoyi-wu','radfm',['RadFM'],['RadFM-Data','RadFM-GGUF']),
            ('上海人工智能实验室','xmcmic','medvint_td',['MedVInT-TD'],['MedVInT-TE','MedVInT-TD-GGUF']),
            ('上海人工智能实验室','Henrychur','mmed_original',['MMedLM2'],
             ['MMedLM2-AWQ','MMedS-Llama-3-8B']),
            ('中国移动（与上海交大联合）','Henrychur','mmed_ins_original',['MMedS-Llama-3-8B'],
             ['MMedLM2','MMedS-Llama-3-8B-Eval']),
            ('上海人工智能实验室','zzh99','sjtu_sat_original',['SAT'],['SAT-Pro','SAT-Nano','SAT-Eval']),
            ('上海人工智能实验室','haoningwu','sjtu_mrgen_original',['MRGen'],['MRGen-Eval','MRGen-GGUF']),
            ('东风汽车（与华中科技大学联合）','H-EmbodVis','simwam_original',['SimWAM'],
             ['SimWAM-RL','SimWAM-Waymo-IL','SimWAM-Eval']),
        ]:
            self.assertIn((vendor,owner,family),crawler.ACCOUNTS)
            cards=[{'id':o+'/'+n,'createdAt':'2026-11-22T00:00:00Z'}
                   for o,n in [(owner,k) for k in originals+rejected]+[('mirror',originals[0])]]
            self.assertCountEqual([x['title'] for x in crawler.select_models(cards,vendor,owner,family,NOW)],
                                  originals)

    def test_exact_qwen_and_swam_releases(self):
        for vendor, owner, family, originals, rejected in [
            ('阿里 Qwen','Qwen','qwen_omni_original',['Qwen3-Omni-30B-A3B-Instruct'],
             ['Qwen3-Omni-30B-A3B-Thinking','Qwen3-Omni-30B-A3B-Instruct-AWQ']),
            ('阿里 Qwen','Qwen','qwen_speech_original',
             ['Qwen3-TTS-12Hz-1.7B-Base','Qwen3-ASR-1.7B'],
             ['Qwen3-TTS-Tokenizer-12Hz','Qwen3-ASR-0.6B']),
            ('阿里 Qwen','Qwen','qwen_world_original',
             ['Qwen-Drive-1.0-4B','Qwen-AgentWorld-35B-A3B'],
             ['Qwen-Drive-1.0-4B-GGUF','Qwen-AgentWorld-35B-A3B-Eval']),
            ('穹彻智能（Noematrix）','FreDERicia','swam_release',['SWAM'],
             ['SWAM-Pretrain','SWAM-Posttrain','SWAM-Eval']),
        ]:
            self.assertIn((vendor,owner,family), crawler.ACCOUNTS)
            cards=[{'id':o+'/'+n,'createdAt':'2026-11-22T00:00:00Z'}
                   for o,n in [(owner,k) for k in originals+rejected]+[('mirror',originals[0])]]
            self.assertCountEqual([x['title'] for x in crawler.select_models(cards,vendor,owner,family,NOW)],
                                  originals)

    def test_gair_ncp_atria_and_sand_canonical_cards(self):
        for vendor, owner, family, original, rejected in [
            ('上海创智学院 GAIR','SII-GAIR-NLP','sii_gair_base','davinci-llm-model',
             ['davinci-llm-data','davinci-llm-model-Eval']),
            ('上海创智学院 GAIR','GAIR','sii_gair_dev','daVinci-Dev-32B',
             ['daVinci-Dev-32B-MT','daVinci-Dev-32B-GGUF']),
            ('上海人工智能实验室','ArchSpace-Collection','ncp_archpreview',
             'NCP_ArchPreview_dolma3_8.9B_Stage2_v3',
             ['NCP_ArchPreview_dolma3_8.9B_Stage2_v2']),
            ('上海人工智能实验室','internlm','atria_dawn_preview','Atria-Dawn-Preview',
             ['Atria-Dawn-Preview-FP8','Atria-Dawn']),
            ('上海创智学院 GAIR','nex-agi','nex_n3_base','Nex-N3-266B-Base',
             ['Nex-N3-266B-Base-FP8','Nex-N3-266B-Phase3','Nex-N3-266B-Base-PretrainData']),
            ('上海人工智能实验室','General-Medical-AI','unimedvl','GMAI_VL_Weight',
             ['GMAI_VL_Weight-FP8','GMAI_VL_Weight-Results']),
            ('上海人工智能实验室','General-Medical-AI','unimedvl','UniMedVL',
             ['UniMedVL-GGUF','UniMedVL-Eval','UniMedVL-2']),
            ('上海人工智能实验室','internlm','sage_med_preview','Sage-Med-Preview',
             ['Sage-Med-Preview-GGUF','Sage-Med-Preview-Eval','Sage-Med']),
            ('上海人工智能实验室','internlm','sage_flash','Sage-S2.1-Flash',
             ['Sage-S2.1-Flash-FP8','Sage-S2.1','Sage-Med-Preview']),
            ('上海创智学院 GAIR','OctoThinker','octothinker_short','OctoThinker-8B-Short-Base',
             ['OctoThinker-8B-Short-Base-GGUF','OctoThinker-8B-Long-Base']),
            ('上海创智学院 GAIR','davinci-prover','davinci_prover','davinci-prover-8B-midtrain',
             ['davinci-prover-8B-midtrain-SFT','davinci-prover-9B-midtrain']),
            ('Sand.ai','sand-ai','sand_magi','MAGI-2-preview',
             ['MAGI-2-preview-GGUF','MAGI-2-preview-eval']),
        ]:
            self.assertIn((vendor,owner,family), crawler.ACCOUNTS)
            cards=[{'id':org+'/'+name,'createdAt':'2026-11-22T00:00:00Z'}
                   for org,name in [(owner,n) for n in [original,*rejected]]+[(owner+'-mirror',original)]]
            self.assertEqual([x['title'] for x in crawler.select_models(
                cards,vendor,owner,family,NOW)],[original])

    def test_jd_preview_groups_with_full_release_without_losing_preview_only(self):
        def card(name, day):
            return {'id': 'jdopensource/'+name, 'createdAt': f'2026-11-{day:02d}T00:00:00Z'}
        cards = [card('JoyAI-VL-Interaction-Preview', 22),
                 card('JoyAI-VL-Interaction', 20), card('JoyAI-Video-Edit-Eval', 29),
                 card('JoyAI-Image-Dataset', 28), card('JoyAI-Image-Edit-Plus', 19)]
        titles = lambda rows: [x['title'] for x in crawler.select_models(
            rows, '京东', 'jdopensource', 'joyai', NOW)]
        self.assertEqual(titles(cards), ['JoyAI-VL-Interaction', 'JoyAI-Image-Edit-Plus'])
        self.assertEqual(titles(cards[:1]), ['JoyAI-VL-Interaction-Preview'])

    def test_meigen_namespace_is_narrow_and_same_vendor_mirrors_collapse(self):
        def card(name, owner, day=22):
            return {'id': owner+'/'+name, 'createdAt': f'2026-11-{day:02d}T00:00:00Z'}
        rows=[
            card('InfiniteTalk', 'MeiGen-AI'),
            card('InfiniteTalk-BF16', 'MeiGen-AI', 29),
            card('Infinite-World', 'MeiGen-AI', 21),
            card('Infinite-World-GGUF', 'MeiGen-AI', 30),
            card('PosterReward_v1', 'MeiGen-AI', 28),
            card('GenEvolve', 'MeiGen-AI', 29),
            card('InfiniteTalk', 'not-meigen', 30),
        ]
        self.assertIn(('美团','MeiGen-AI','meigen'),crawler.ACCOUNTS)
        self.assertEqual([c['title'] for c in crawler.select_models(rows,'美团','MeiGen-AI','meigen',NOW)],
                         ['InfiniteTalk','Infinite-World'])
        card2=card('PosterOmni_v1','MeiGen-AI')
        self.assertEqual(crawler.select_models([card2],'美团','MeiGen-AI','meigen',NOW)[0]['title'],'PosterOmni_v1')
        with patch.object(crawler,'load_models',side_effect=lambda account: (
                [card('InfiniteTalk','meituan-longcat',25),card('LongCat-2.0','meituan-longcat')]
                if account=='meituan-longcat' else rows if account=='MeiGen-AI' else [])):
            results,failures=crawler.scan_model_cards(NOW)
        self.assertEqual(failures,[])
        self.assertEqual(len(results),3)
        self.assertTrue(any(c['url']=='https://huggingface.co/MeiGen-AI/InfiniteTalk' for c in results))
        self.assertFalse(any(c['url']=='https://huggingface.co/meituan-longcat/InfiniteTalk' for c in results))

    def test_narrow_longcat_routes_do_not_leak_derivatives_through_broad_feed(self):
        names=['LongCat-2.0','LongCat-AudioDiT-1B','LongCat-AudioDiT-3.5B',
               'LongCat-AudioDiT-3.5B-Eval','LongCat-Flash-Lite','LongCat-Flash-Lite-Sparse',
               'LongCat-Flash-Lite-Sparse-AWQ','LongCat-Flash-Lite-Sparse-32K']
        rows=[dict(id='meituan-longcat/'+n,createdAt='2026-12-01T00:00:00Z') for n in names]
        with patch.object(crawler,'load_models',side_effect=lambda a:rows if a=='meituan-longcat' else []):
            cards,failures=crawler.scan_model_cards(NOW)
        self.assertEqual(failures,[])
        self.assertEqual({c['title'] for c in cards},{names[i] for i in (0,1,2,4,5)})

    def test_uni_variants_do_not_leak_from_broad_ant_feed(self):
        names=['LLaDA2.0-Uni','LLaDA2.0-Uni-Eval','LLaDA2.0-Mini']
        rows=[dict(id='inclusionAI/'+n,createdAt='2026-12-01T00:00:00Z') for n in names]
        with patch.object(crawler,'load_models',side_effect=lambda a:rows if a=='inclusionAI' else []):
            cards,failures=crawler.scan_model_cards(NOW)
        self.assertEqual(failures,[])
        self.assertEqual({c['title'] for c in cards},{names[0],names[2]})

    def test_undercovered_document_and_reasoning_model_routes_are_exact(self):
        cases = [
            ('DeepGlint-AI', '格灵深瞳 DeepGlint', 'deepglint_unime_original',
             ['UniME-R1-4B', 'UniME-LLaVA-OneVision-7B'],
             ['UniME-R1-4B-AWQ', 'UniME-R1-4B-Eval', 'UniME-R1-4B-LoRA']),
            ('DeepGlint-AI', '格灵深瞳 DeepGlint', 'deepglint_unidoc_original',
             ['UniDoc-RL-7B'], ['UniDoc-RL-7B-GGUF', 'UniDoc-RL-7B-Dataset']),
            ('lightonai', 'LightOn', 'lighton_ocr_original',
             ['LightOnOCR-2-1B', 'LightOnOCR-1B-1025'],
             ['LightOnOCR-2-1B-GGUF', 'LightOnOCR-2-1B-Eval', 'LightOnOCR-Bench']),
            ('miromind-ai', 'MiroMind', 'miromind_thinker_original',
             ['MiroThinker-v1.5-30B', 'MiroThinker-1.7-mini'],
             ['MiroThinker-v1.5-30B-FP8', 'MiroThinker-1.7-mini-eval', 'MiroThinker-1.7-mini-lora']),
        ]
        for account, vendor, family, positives, negatives in cases:
            with self.subTest(family=family):
                self.assertIn((vendor, account, family), crawler.ACCOUNTS)
                self.assertIn(family, crawler.MODEL_CARD_ONLY)
                rows = [dict(id=account+'/'+n, createdAt='2026-11-22T00:00:00Z')
                        for n in positives + negatives]
                rows.append(dict(id='unrelated/'+positives[0], createdAt='2026-11-23T00:00:00Z'))
                self.assertEqual({x['title'] for x in crawler.select_models(
                    rows, vendor, account, family, NOW)}, set(positives))

    def test_dexmal_ubtech_native_routes(self):
        cases = [
            ('原力灵机 Dexmal', 'Dexmal', 'dexmal_dm1_flash_original',
             ['DM1-Flash'], ['DM1-Flash-AWQ', 'DM1-Flash-LocoManiLab', 'DM1-Flash-Eval']),
            ('优必选', 'UBTECH-Robotics', 'ubtech_thinker_original',
             ['Thinker-WM', 'Thinker-4B'], ['Thinker-WM-GGUF', 'Thinker-4B-LoRA', 'Thinker-WM-Eval']),
        ]
        for vendor, account, family, positives, negatives in cases:
            with self.subTest(family=family):
                self.assertIn((vendor, account, family), crawler.ACCOUNTS)
                self.assertIn(family, crawler.MODEL_CARD_ONLY)
                rows = [dict(id=account+'/'+n, createdAt='2026-11-22T00:00:00Z')
                        for n in positives + negatives]
                rows += [dict(id='other/'+positives[0], createdAt='2026-11-23T00:00:00Z')]
                self.assertEqual({x['title'] for x in crawler.select_models(
                    rows, vendor, account, family, NOW)}, set(positives))

    def test_releases_reject_off_repo_and_nonpublished(self):
        repo = "Tencent-Hunyuan/Hy3"
        def release(tag, name=None, **extra):
            return {"tag_name": tag, "html_url": f"https://github.com/{repo}/releases/tag/{tag}",
                    "name": name, "published_at": "2026-12-01T00:00:00Z", **extra}
        bad = release("3.1.8")
        bad["html_url"] = bad["html_url"].replace("/Hy3/", "/Hy30/")
        rows = [release("v3.1.0", "Hy3-3.1 release"), release("v3.1.0"),
                release("v3.1.1", "CLI release"), release("v3.1.2", draft=True),
                release("v3.1.3", prerelease=True), release("v3.1.4-FP8"), bad,
                release("../bad")]
        self.assertEqual(crawler.select_releases(rows, "腾讯", repo, NOW), [{
            "vendor": "腾讯", "title": "Hy3-3.1 release",
            "url": "https://github.com/Tencent-Hunyuan/Hy3/releases/tag/v3.1.0",
            "date": "2026-12-01",
        }])

    def test_partial_api_failure_keeps_other_sources(self):
        def loader(repo):
            if repo.endswith("Hy3"):
                raise OSError("timeout")
            if repo.endswith("Hyra-results"):
                tag="hyff-v0.2.0"
                return [{"tag_name":tag,"html_url":f"https://github.com/{repo}/releases/tag/{tag}",
                         "assets":[{"name":"hyff-mat-pro-weights.safetensors","size":97495524,
                                    "state":"uploaded","created_at":"2026-12-01T00:00:00Z"}]}]
            return [{"tag_name": "v1", "html_url": f"https://github.com/{repo}/releases/tag/v1",
                     "published_at": "2026-12-01T00:00:00Z"}]
        with patch.object(crawler,"load_releases",side_effect=loader):
            cards,failures=crawler.scan_model_releases(NOW)
        self.assertEqual(len(cards), len(crawler.GITHUB_REPOS)-1)
        self.assertEqual(failures,["Tencent-Hunyuan/Hy3"])

    def test_github_release_rate_limit_stops_remaining_requests(self):
        repos = [('腾讯', 'Tencent-Hunyuan/Hy3'),
                 ('美团', 'meituan-longcat/LongCat-2.0'),
                 ('小米', 'XiaomiMiMo/MiMo-V2-Flash')]
        row = {'tag_name': 'v1', 'html_url': 'https://github.com/Tencent-Hunyuan/Hy3/releases/tag/v1',
               'published_at': '2026-12-01T00:00:00Z'}
        errors = [HTTPError('https://api.github.com', 403, 'rate limit exceeded', None, None),
                  HTTPError('https://api.github.com', 403, 'Forbidden', {'X-RateLimit-Remaining': '0'}, None),
                  HTTPError('https://api.github.com', 403, 'Forbidden', {'Retry-After': '60'}, None),
                  HTTPError('https://api.github.com', 429, 'Too Many Requests', None, None)]
        for error in errors:
            with self.subTest(error=error):
                with patch.object(crawler,'GITHUB_REPOS',repos), patch.object(crawler,'load_releases',side_effect=[[row],error]) as load:
                    cards, failures = crawler.scan_model_releases(NOW)
                self.assertEqual(load.call_count,2)
                self.assertEqual(len(cards),1)
                self.assertEqual(failures,[repo for _,repo in repos[1:]])

    def test_github_release_plain_forbidden_is_repository_specific(self):
        repos = [('腾讯', 'Tencent-Hunyuan/Hy3'), ('美团','meituan-longcat/LongCat-2.0')]
        forbidden = HTTPError('https://api.github.com',403,'Forbidden',None,None)
        with patch.object(crawler,'GITHUB_REPOS',repos), patch.object(crawler,'load_releases',side_effect=[forbidden,[]]) as load:
            cards, failures = crawler.scan_model_releases(NOW)
        self.assertEqual(load.call_count,2)
        self.assertEqual(cards,[])
        self.assertEqual(failures,[repos[0][1]])

    def test_shared_namespace_loaded_once_and_attribution_stays_separate(self):
        sources=[('华为','Team-ACE','toolace'),('腾讯','Team-ACE','envace'),
                 ('微软研究院','microsoft','mage')]
        def load(source):
            models={'Team-ACE':['ToolACE-2.5-Llama-3.1-8B','EnvACE-Qwen3-8B'],
                    'microsoft':['Mage-VL']}
            return [dict(id=f'{source}/{name}',createdAt='2026-12-01T00:00:00Z')
                    for name in models[source]]
        with patch.object(crawler,'ACCOUNTS',sources), patch.object(crawler,'load_models',side_effect=load) as mocked:
            cards,failures=crawler.scan_model_cards(NOW)
            self.assertEqual(mocked.call_count,2)
        self.assertEqual(failures,[])
        self.assertEqual([(c['vendor'],c['title']) for c in cards],
                         [('华为','ToolACE-2.5-Llama-3.1-8B'),('腾讯','EnvACE-Qwen3-8B'),('微软研究院','Mage-VL')])
        def failed(source):
            if source=='Team-ACE':
                raise OSError('timeout')
            return load(source)
        with patch.object(crawler,'ACCOUNTS',sources), patch.object(crawler,'load_models',side_effect=failed) as mocked:
            cards,failures=crawler.scan_model_cards(NOW)
            self.assertEqual(mocked.call_count,2)
        self.assertEqual(failures,['Team-ACE'])
        self.assertEqual([c['vendor'] for c in cards],['微软研究院'])

    def test_papers_respect_rate_limit_without_retry(self):
        too_many = HTTPError('https://huggingface.co/api/daily_papers', 429,
                             'Too Many Requests', None, None)
        with patch.object(crawler, 'load_day', side_effect=too_many) as load:
            with self.assertRaisesRegex(ValueError, 'keeping previous snapshot'):
                crawler.scan_papers(NOW)
            self.assertEqual(load.call_count, 1)
        with patch.object(crawler, 'load_day', side_effect=[[], too_many]) as load:
            feeds, failures = crawler.scan_papers(NOW)
            self.assertEqual(feeds, [[]])
            self.assertEqual(failures, [(NOW.date()-timedelta(days=i)).isoformat()
                                        for i in range(1, 7)])
            self.assertEqual(load.call_count, 2)

    def test_paper_partial_failure_and_total_failure(self):
        rows=[{"paper":{"id":"2612.12345","title":"Hy3-Preview"}}]
        with patch.object(crawler,"load_day",side_effect=[OSError("timeout"),rows,[],[],[],[],[]]):
            feeds,failures=crawler.scan_papers(NOW)
        self.assertEqual(feeds[0],rows)
        self.assertEqual(failures,["2026-12-05"])
        with patch.object(crawler,"load_day",side_effect=OSError("timeout")):
            with self.assertRaisesRegex(ValueError,"keeping previous snapshot"):
                crawler.scan_papers(NOW)


if __name__ == "__main__":
    unittest.main()




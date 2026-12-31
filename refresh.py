"""Fetch bounded public paper, model-card and release leads; never score them."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request,urlopen

ROOT=Path(__file__).resolve().parent
# Versioned tokens avoid generic words such as "ring", “KAT”, and "Pangu".
FAMILY_PATTERNS = {
    'dexmal_dm1_flash_original': r'dm1[-_]flash$',
    'ubtech_thinker_original': r'thinker[-_](?:wm|4b)$',
    'deepglint_unime_original': r'(?:unime[-_]r\d+[-_]\d+(?:\.\d+)?b|unime[-_]llava[-_]onevision[-_]\d+(?:\.\d+)?b)$',
    'deepglint_unidoc_original': r'unidoc[-_]rl[-_]\d+(?:\.\d+)?b$',
    'lighton_ocr_original': r'lightonocr[-_](?:\d+[-_])?\d+(?:\.\d+)?b(?:[-_]\d{4})?$',
    'miromind_thinker_original': r'mirothinker[-_]v?\d+\.\d+[-_](?:\d+(?:\.\d+)?b|mini)$',
    'zai_ui2code_n_original': r'ui2code_n$',
    'huawei_mantisv2_original': r'mantisv2$',
    'zai_glm5_reviewed': r'glm-5\.[12]$',
    'zai_cogvideox_reviewed': r'cogvideox-5b$',
    'zai_cogview_reviewed': r'cogview(?:4-6b|3-plus-3b)$',
    'zai_glm_image_original': r'glm-image$',
    'zai_glmtts_original': r'glm-tts$',
    'zai_scail2_original': r'scail-2$',
    'damo_rynnworld_4d_original': r'rynnworld-4d$',
    'damo_rynnworld_teleop_original': r'rynnworld-teleop(?:-causal)?$',
    'damo_worldvla_original': r'worldvla$',
    'damo_rynnvla001_original': r'rynnvla-001-7b-base$',
    'damo_rynnec_original': r'rynnec-(?:2b|7b)$',
    'damo_rynnvalue_original': r'rynnvalue-(?:4b|8b)$',
    'step_nextstep1_original': r'nextstep-1-large$',
    'step_nextstep11_original': r'nextstep-1\.1(?:-pretrain)?$',
    'step37_flash_original': r'step-3\.7-flash$',
    'huawei_tabby_original': r'tabby(?:-pretrain)?$',
    'huawei_unilat3d_original': r'unilat3d$',
    'step5_preview_original': r'step-5-preview-bf16$',
    'molinx_neso_original': r'neso-(?:4b|27b)$',
    'damo_rynnvla_latent_original': r'rynnvla-latent-(?:2b|4b)$',
    'damo_rynnworld_latent_original': r'rynnworld-latent$',
    'damo_rynnvla002_original': r'rynnvla-002$',
    'damo_rynnbrain_original': r'rynnbrain-(?:2b|8b)$',
    'damo_rynnbrain11_original': r'rynnbrain1\.1-(?:2b|9b|122b-a10b)$',
    'damo_rynnunify_original': r'rynnunify-base$',
    'damo_holoct_original': r'holoct-(?:4b|8b)$',
    'damo_lumos_1_original': r'lumos-1$',
    'damo_lumos_x_original': r'lumosx$',
    'ant_ming_flash_omni_original': r'ming-flash-omni-(?:preview|2\.0)$',
    'ant_ming_lite_uni_original': r'ming-lite-uni$',
    'ant_ming_lite_omni_original': r'ming-lite-omni(?:-1\.5)?$',
    'ant_zwz_initial_original': r'zwz-8b$',
    'ant_ming_videomar_original': r'ming-videomar$',
    'paddle_formulanet_original': r'pp-formulanet-l$',
    'dexforce_unitas_original': r'unitas$',
    'longcat_lsa_original': r'longcat-flash-lite-sparse$',
    'longcat_20_original': r'longcat-2\.0$',
    'gander_original': r'gander$',
    'xlance_xturnix_original': r'xturnix-(?:pt|zh-base)$',
    'baidu_unlimited_ocr_v1_original': r'unlimited-ocr$',
    'sense_realita_v1_original': r'sensenova-realita-v1\.0$',
    'zyphra_zaya15_diffusion_original': r'zaya1\.5-8b-diffusion$',
    'seed_genfirst_original': r'genfirst$',
    'ant_ming_image02_design_original': r'ming-image-0\.2-design(?:-layer)?$',
    'speechcolab_gigaspeech3_original': r'gigaspeech3_model$',
    'baidu_unlimited_svg_original': r'unlimited-svg$',
    'google_magenta_mrt3_original': r'magenta-realtime-3$',
    'xlance_tiny_original': r'tinyaudio$',
    'xlance_meanaudio_original': r'meanaudio$',
    'xlance_resonate_original': r'resonate$',
    'xiaomi_dasheng_adopted': r'(?:dasheng-0\.6b|dashengtokenizer)$',
    'xiaomi_dasheng_gen_original': r'midashenglm-gen$',
    'x_lance_xlive_original': r'x-live-base$',
    'ant_ring_lite_initial': r'ring-lite$',
    'ant_ring_linear_original': r'ring-flash-linear-2\.0$',
    'longcat_25_original': r'longcat-2\.5$',
    'tencent_gae_d64_original': r'gae-d64-1b$',
    'tencent_rolling_forcing_original': r'rollingforcing$',
    'tencent_worldcrafter_base_original': r'worldcrafter-base$',
    'ant_ming_uniaudio_original': r'ming-uniaudio-16b-a3b$',
    'baidu_docparse_original': r'(?:unlimited[-_]ocr[-_]2|hpd[-_]parsing)$',
    'spark_wan_original': r'sparkwan2\.1[-_]t2v[-_]14b[-_]720p[-_]0\.97sparsity$',
    'qianfan_vl_original': r'qianfan[-_]vl[-_]3b$',
    'qianfan_ocr_original': r'qianfan[-_]ocr$',
    'mt_forcing_original': r'mt[-_]forcing$',
    'xiaomi_onevl_original': r'onevl[-_]navsim$',
    'prism_hunyuan_original': r'prism$',
    'omniweaving_original': r'hy[-_]omniweaving$',
    'longcat_avatar_initial_original': r'longcat[-_]video[-_]avatar$',
    'baidu_nava_original': r'nava$',
    'horizon_uni3r_original': r'uni3r$',
    'horizon_nodrift3r_original': r'nodrift3r$',
    'tencent_looking_ahead_original': r'looking-ahead$',
    'tencent_hy_world2_original': r'hy-world-2\.0$',
    'tencent_worldplay_original': r'hy-worldplay$',
    'tencent_voyager_original': r'hunyuanworld-voyager$',
    'tencent_multics_original': r'multics$',
    'kwaikolors_cotyle_original': r'cotyle$',
    'horizon_holobrain_original': r'holobrain[-_]v0\.0[-_](?:gd|qwen)$',
    'horizon_holobrain05_original': r'holobrain[-_]v0\.5(?:[-_]discrete)?$',
    'paddle_docbee_original': r'(?:ppdocbee-2b-1129|ppdocbee2-3b)$',
    'kling_robomaster_original': r'robomaster$',
    'horizon_hwm0_original': r'hwm-0-robodojo$',
    'horizon_cogwam_original': r'cogwam$',
    'horizon_ego4wam_original': r'ego4wam$',
    'baidu_cas_uie_original': r'uie[-_]base[-_]en(?![.A-Za-z0-9_-])',
    'baidu_ernie_code_original': r'ernie[-_]code[-_]560m$',
    'deepseek_flash1214_original': r'deepseek-v4\.1-flash-1214$',
    'deepseek_dspark_original': r'deepseek[-_]v4[-_](?:flash|pro)[-_]dspark$',
    'longcat_video_original': r'longcat[-_]video$',
    'longcat_video_avatar15_original': r'longcat[-_]video[-_]avatar[-_]1\.5$',
    'longcat_image_original': r'longcat[-_]image$',
    'qwen4_35_original': r'qwen4[-_]35b[-_]a3b$',
    'hy4_flagship_original': r'hy4$',
    'hy4_flash_original': r'hy4[-_]flash$',
    'dfly2_original': r'hy4[-_]flash[-_]dfly2[-_]b6$',
    'pacore_original': r'pacore[-_]8b$',
    'ovr_original': r'ovr[-_]7b[-_]rl$',
    'step3_vl_original': r'step3[-_]vl[-_]10b$',
    'tailsteer_original': r'sensenova[-_]u1\.5[-_]8b[-_]mot[-_]tailsteer$',
    'ernie_image_original': r'ernie[-_]image$',
    'cubecomposer_original': r'cubecomposer$',
    'nvcomposer_original': r'nvcomposer$',
    'gencompositor_original': r'gencompositor$',
    'vast_edenlive_original': r'edenlive$',
    'amphionlive_original': r'amphionlive[-_]1\.0[-_]9b$',
    'ant_ling32_flash_original': r'ling-3\.2-flash$',
    'ant_zwz_sante_original': r'(?:zwz2[-_](?:4b|27b)|lingsante[-_]3\.1[-_]flash)$',
    'tele_robotics_original': r'(?:smart[-_]vla|prts[-_]4b|almi[-_]trans|assemlm[-_]v1)$',
    'keye_video_reasoning_original': r'(?:videotemp[-_]o3|thyme[-_]rl)$',
    'keye_vl2_original': r'keye[-_]vl[-_]2\.0[-_]30b[-_]a3b$',
    'spark_tts_original': r'spark[-_]tts[-_]0\.5b$',
    'meituan_robotics0_original': r'meituan[-_]robotics[-_]0$',
    'kelix_aedit_original': r'kelix[-_]aedit$',
    'onereason_original': r'onereason[-_]8b[-_]pretrain[-_]competition$',
    'ksa_original': r'ksa[-_](?:1\.9b|4b)[-_]base$',
    'ksa_v2_original': r'ksa[-_]v2[-_](?:1\.9b|4b)[-_]base$',
    'dasheng_audiogen_original': r'dasheng[-_]audiogen$',
    'dreamx_creator_original': r'dreamx[-_]creator$',
    'xing_audio_tools_original': r'xing[-_]audio[-_](?:realjudge|unife)(?![.A-Za-z0-9_-])',
    'kat_v1_original': r'kat[-_]v1[-_]40b(?![.A-Za-z0-9_-])',
    'kat_hipo_original': r'hipo[-_]8b(?![.A-Za-z0-9_-])',
    'xing_audio_asr_original': r'xing[-_]audio[-_](?:dialectasr|nvvasr)(?![.A-Za-z0-9_-])',
    'longcat_audiodit2_original': r'longcat[-_]audiodit2[-_](?:ar[-_]2\.5b|nar[-_]3\.5b)(?![.A-Za-z0-9_-])',
    'lewam_original': r'lewam(?![.A-Za-z0-9_-])',
    'vgr_searcher_original': r'vgr[-_]searcher[-_]9b(?![.A-Za-z0-9_-])',
    'aha_wam_original': r'aha[-_]wam[-_]robotwin2\.0(?![.A-Za-z0-9_-])',
    'wave0_original': r'wave[-_]0[-_]libero(?![.A-Za-z0-9_-])',
    'xiaomi_xr1_original': r'xiaomi[-_]robotics[-_]1[-_]5b(?![.A-Za-z0-9_-])',
    'vino_original': r'vino[-_]weight(?![.A-Za-z0-9_-])',
    'bridgevla_paper': r'bridgevla(?:\+\+)?(?![.+A-Za-z0-9_-])',
    'confucius_r2t2_original': r'confucius4[-_]r2t2(?![.A-Za-z0-9_-])',
    'ervla_original': r'pretrain(?![.A-Za-z0-9_-])',
    'xwam_original': r'x[-_]wam[-_]checkpoints(?![.A-Za-z0-9_-])',
    'crosswam_original': r'crosswam(?![.A-Za-z0-9_-])',
    'aura_original': r'aura(?:[-_]2)?(?![.A-Za-z0-9_-])',
    'rotvla_original': r'rotvla(?![.A-Za-z0-9_-])',
    'wadi_original': r'wadi(?![.A-Za-z0-9_-])',
    'youtu_vl_a4b_original': r'youtu-vl-a4b-base(?=$)',
    'wemm_omni_original': r'wemm[-_]embedding[-_]omni[-_](?:0\.9|3|5|9)b(?![.A-Za-z0-9_-])|wemm[-_]embedding[-_]omni[-_]35b[-_]a3b(?![.A-Za-z0-9_-])',
    'meanvc_original': r'meanvc2?(?![.A-Za-z0-9_-])',
    'sembridge_original': r'sembridge(?![.A-Za-z0-9_-])',
    'msvae_original': r'msvae(?![.A-Za-z0-9_-])',
    'ant_duo_original': r'duo[-_](?:1\.0|1\.2)[-_]causal[-_]base(?![.A-Za-z0-9_-])',
    'ant_video_original': r'(?:invoker[-_]render[-_]1\.0|zoomgain[-_]9b)(?![.A-Za-z0-9_-])',
    'grow_wavcube_original': r'(?:grow|wavcube)(?![.A-Za-z0-9_-])',
    'clf5_v1_original': r'cross[-_]lingual[-_]f5[-_]tts(?![.A-Za-z0-9_-])',
    'clf5_v2_original': r'cross[-_]lingual[-_]f5[-_]tts[-_]2(?![.A-Za-z0-9_-])',
    'chemdfm_r_original': r'chemdfm[-_]r[-_]14b(?![.A-Za-z0-9_-])',
    'matverse_original': r'matverse[-_]1\.0(?![.A-Za-z0-9_-])',
    'xvoice_original': r'x[-_]voice(?![.A-Za-z0-9_-])',
    'habibi_original': r'habibi[-_]tts(?![.A-Za-z0-9_-])',
    'soul_sac_original': r'sac[-_]16k[-_]37_5hz(?![.A-Za-z0-9_-])',
    'hy_embodied_original': r'hy[-_]embodied[-_](?:0\.5(?:[-_]vla[-_]umi)?|vlm[-_]1\.0)(?![.A-Za-z0-9_-])',
    'apexio_original': r'hy[-_]embodied[-_]apexio[-_]1\.0[-_]m[-_]hy05(?![.A-Za-z0-9_-])',
    'physvlm_original': r'physvlm[-_]qwen2\.5[-_]3b(?![.A-Za-z0-9_-])',
    'memflow_original': r'memflow(?![.A-Za-z0-9_-])',
    'timeple_original': r'timeple(?![.A-Za-z0-9_-])',
    'wall_oss_05': r'wall[-_]oss[-_]0\.5(?![.A-Za-z0-9_-])',
    'maskwam': r'maskwam(?![.A-Za-z0-9_-])',
    'imagewam_original': r'imagewam[-_]flux\.2[-_]4b[-_]libero(?![.A-Za-z0-9_-])',
    'posevla_original': r'posevla[-_]stage1(?![.A-Za-z0-9_-])',
    'xtokenizer_original': r'x[-_]tokenizer(?![.A-Za-z0-9_-])',
    'mundo_original': r'mundo(?![.A-Za-z0-9_-])',
    'dnavit_method': r'dnavit(?![.A-Za-z0-9_-])',
    'ace_original': r'(?:ace[-_]brain[-_]0\.5[-_]8b|kairos3\.2[-_]wam[-_]14b[-_]base)(?![.A-Za-z0-9_-])',
    'puffin_original': r'puffin[-_]world(?![.A-Za-z0-9_-])',
    'nexus_original': r'nexus(?![.A-Za-z0-9_-])',
    'fvq_original': r'fvq(?![.A-Za-z0-9_-])',
    'gstar_original': r'g[-_]star(?![.A-Za-z0-9_-])',
    'r2se_original': r'r2se[-_]weights(?![.A-Za-z0-9_-])',
    'hdp_original': r'dp[-_]vla(?![.A-Za-z0-9_-])',
    'drive_moe_original': r'drivemoe(?![.A-Za-z0-9_-])',
    'open_drive_papers': r'(?:simscale|resim|beyonddrive|meanfuser)(?![.A-Za-z0-9_-])',
    'xiaomi_vla_original': r'(?:recogdrive[-_]2b[-_]rl|unidrivevla[-_]nusc[-_]base[-_]stage3)(?![.A-Za-z0-9_-])',
    'xiaomi_world_original': r'(?:drivelaw|reworld)(?![.A-Za-z0-9_-])',
    'xiaomi_driveva_original': r'(?:driveva|universe)(?![.A-Za-z0-9_-])',
    'hermes_original': r'hermes(?![.A-Za-z0-9_-])',
    'hermes_plus_original': r'hermesv2(?![.A-Za-z0-9_-])',
    'xiaomi_ev_original': r'(?:orion|minddrive)(?![.A-Za-z0-9_-])',
    'meituan_luve_original': r'luve(?![.A-Za-z0-9_-])',
    'qwen_web_pe': r'(?:webworld[-_]32b|qwen[-_]image[-_]2\.1[-_]pe[-_]t2i)(?![.A-Za-z0-9_-])',
    'pmc_llama': r'pmc[-_]llama[-_]13b(?![.A-Za-z0-9_-])',
    'radfm': r'radfm(?![.A-Za-z0-9_-])',
    'medvint_td': r'medvint[-_]td(?![.A-Za-z0-9_-])',
    'simwam_original': r'simwam(?![.A-Za-z0-9_-])',
    'sjtu_sat_original': r'sat(?![.A-Za-z0-9_-])',
    'sjtu_mrgen_original': r'mrgen(?![.A-Za-z0-9_-])',
    'mmed_ins_original': r'mmeds[-_]llama[-_]3[-_]8b(?![.A-Za-z0-9_-])',
    'mmed_original': r'mmedlm2(?![.A-Za-z0-9_-])',
    'qwen_omni_original': r'qwen3[-_]omni[-_]30b[-_]a3b[-_]instruct(?![.A-Za-z0-9_-])',
    'qwen_speech_original': r'(?:qwen3[-_]tts[-_]12hz[-_]1\.7b[-_]base|qwen3[-_]asr[-_]1\.7b)(?![.A-Za-z0-9_-])',
    'qwen_world_original': r'(?:qwen[-_]drive[-_]1\.0[-_]4b|qwen[-_]agentworld[-_]35b[-_]a3b)(?![.A-Za-z0-9_-])',
    'swam_release': r'swam(?![.A-Za-z0-9_-])',
    'unimedvl': r'(?:unimedvl|gmai[-_]vl[-_]weight)(?![.A-Za-z0-9_-])',
    'nex_n3_base': r'nex[-_]n3[-_]266b[-_]base(?![.A-Za-z0-9_-])',
    'sage_med_preview': r'sage[-_]med[-_]preview(?![.A-Za-z0-9_-])',
    'sage_flash': r'sage[-_]s2\.1[-_]flash(?![.A-Za-z0-9_-])',
    'octothinker_short': r'octothinker[-_]8b[-_]short[-_]base(?![.A-Za-z0-9_-])',
    'davinci_prover': r'davinci[-_]prover[-_]8b[-_]midtrain(?![.A-Za-z0-9_-])',
    'sii_gair_base': r'davinci[-_]llm[-_]model(?![.A-Za-z0-9_-])',
    'sii_gair_dev': r'davinci[-_]dev[-_](?:32|72)b(?![.A-Za-z0-9_-])',
    'ncp_archpreview': r'ncp[-_]archpreview[-_]dolma3[-_]8\.9b[-_]stage2[-_]v3(?![.A-Za-z0-9_-])',
    'atria_dawn_preview': r'atria[-_]dawn[-_]preview(?![.A-Za-z0-9_-])',
    'sand_magi': r'magi[-_](?:1|2[-_]preview)(?![.A-Za-z0-9_-])',
    'ifm_pan': r'pan[-_]?2(?![.A-Za-z0-9_-])',
    'ifm_k2_horizon': r'k2[-_]horizon[-_]375b[-_]a23b(?![.A-Za-z0-9_-])',
    'tiiny_smallthinker': r'smallthinker[-_](?:4ba0\.6b|21ba3b)[-_]instruct(?![.A-Za-z0-9_-])',

    'nvidia_longlive': r'(?:longlive[-_](?:1\.3b|2\.0[-_]5b)|long[-_]wam[-_]libero[-_]idm|agentic[-_]longlive[-_]planner[-_]qwen3[-_]8b)(?![.A-Za-z0-9_-])',

    'xiaomi_milmmt_originals': r'milmmt[-_]46[-_]12b[-_](?:pretrain|v1\.0)(?![.A-Za-z0-9_-])',
    'robbyant_lingbot_world_map': r'(?:lingbot[-_]world[-_]v2[-_]14b[-_]causal[-_]pretrain|lingbot[-_]map(?:[-_]v2[-_]base[-_]streaming)?)(?![.A-Za-z0-9_-])',
    'robbyant_lingbot_first_generation': r'(?:lingbot[-_]world[-_]base[-_]cam|lingbot[-_]va[-_]base|lingbot[-_]depth[-_]pretrain[-_]vitl[-_]14[-_]v0\.5)(?![.A-Za-z0-9_-])',
    'xiaomi_mimo_asr_original': r'mimo[-_]v2\.5[-_]asr(?![.A-Za-z0-9_-])',
    'robbyant_ppmem_original': r'ppmem(?![.A-Za-z0-9_-])',
    'xiaomi_tts_prism_original': r'tts[-_]prism[-_]7b(?![.A-Za-z0-9_-])',
    'robbyant_lingbot_vision_vla': r'(?:lingbot[-_]vision[-_]vit[-_]giant|lingbot[-_]vla[-_](?:4b|v2[-_]6b))(?![.A-Za-z0-9_-])',
    'xiaomi_dasheng_spatial': r'midashenglm[-_]spatial(?![.A-Za-z0-9_-])',
    'robbyant_lingbot_video': r'lingbot[-_]video[-_]moe[-_]30b[-_]a3b(?![.A-Za-z0-9_-])',
    'kling_media_releases': r'(?:videmo[-_](?:3|7)b|streamhoi)(?![.A-Za-z0-9_-])',
    'kling_world_releases': r'(?:handsonworld|decmem|multishotmaster)(?![.A-Za-z0-9_-])',
    'voxmel': r'voxmel(?:[-_](?:0\.3|0\.6)b)?(?![.A-Za-z0-9_-])',
    'xiaomi_robotics_u': r'xiaomi[-_]robotics[-_]u[01](?![.A-Za-z0-9_-])',
    'lumina_dimoo': r'lumina[-_]dimoo(?![.A-Za-z0-9_-])',
    'llada_uni': r'llada2\.0[-_]uni(?![.A-Za-z0-9_-])',
    'agentdog_2': r'agentdog2[-_]qwen3\.5[-_]4b(?![.A-Za-z0-9_-])',
    'stepguard': r'stepguard(?![.A-Za-z0-9_-])',
    'ant_llada_ui_image_venus': r'(?:llada[-_](?:ui|image)|ui[-_]venus[-_]2[-_]9b)(?![.A-Za-z0-9_-])',
    'agentdog_15': r'agentdog1\.5[-_]unified[-_]qwen3\.5[-_]4b(?![.A-Za-z0-9_-])',
    'soulx_media': r'soulx[-_](?:podcast[-_]1\.7b|singer|flashtalk[-_]14b)(?![.A-Za-z0-9_-])',
    'echo_wm': r'echo[-_]?wm(?![.A-Za-z0-9_-])',
    'soulx_speech': r'soulx[-_](?:transcriber|duplug(?:[-_]0\.6b)?)(?![.A-Za-z0-9_-])',
    'echo_infinity': r'echo[-_]infinity(?![.A-Za-z0-9_-])',
    'vidu_s3': r'vidu[-_ ]s3(?![.A-Za-z0-9_-])',
    'xiaomi_seerray': r'xiaomi[-_](?:ocr|lens)[-_]0(?![.A-Za-z0-9_-])',
    'abot_ocr': r'abot[-_]ocr(?![.A-Za-z0-9_-])',
    'meituan_agent': r'(?:evocua[-_](?:8|32)b[-_]20260105|memocr[-_]7b)(?![.A-Za-z0-9_-])',
    'looped_dit': r'looped[-_]dit[-_]b16(?![.A-Za-z0-9_-])',
    'longcat_audiodit': r'longcat[-_]audiodit[-_](?:1|3\.5)b(?![.A-Za-z0-9_-])',
    'longcat_lite': r'longcat[-_]flash[-_]lite(?![.A-Za-z0-9_-])',
    'longcat_prover': r'longcat[-_]flash[-_]prover(?![.A-Za-z0-9_-])',
    'xing_teleocr': r'(?:xing4\.1[-_]preview|teleocr)(?![.A-Za-z0-9_-])',
    'yuanbao_reranker_v15_original': r'tencent-yuanbao-reranker-v1\.5-0\.4b$',
    'nanbeige_early_originals': r'nanbeige(?:4-3b-base|4\.[12]-3b)$',
    'adatutorank_original': r'adatutorank-8b$',
    'nanbeige_43_original': r'nanbeige4\.3-3b$',
    'yuanbao_reranker': r'yuanbao[-_]reranker[-_](?:0\.6|4|8)b(?![.A-Za-z0-9_-])',
    'longcat_avatar': r'longcat[-_]video[-_]avatar[-_]1\.6(?![.A-Za-z0-9_-])',
    'toolace': r'toolace[-_](?:8b|2(?:\.5)?[-_]llama[-_]3\.1[-_]8b)(?![.A-Za-z0-9_-])',
    'envace': r'envace[-_]qwen3[-_](?:1\.7|8)b(?![.A-Za-z0-9_-])',
    'sensenova_u': r'sensenova[-_]u\d+(?:\.\d+)?[-_]\d+b[-_]mot(?![.A-Za-z0-9_-])',
    'mage': r'mage[-_](?:vl(?:[-_]cowork)?|flow(?:[-_]edit)?(?:[-_](?:base|turbo))?)(?![.A-Za-z0-9_-])',
    'ernie_vilg': r'ernie[-_. ]vilg[-_. ]v?\d+(?:\.\d+)*',
    'gamescaling': r'gamescaling[-_](?:0\.8|2|9|27)b[-_]s[13](?![.A-Za-z0-9_-])',
    'abot_world_iris': r'abot[-_]world[-_]0[-_]5[-_]5b[-_]iris(?![.A-Za-z0-9_-])',
    'motus2_stage1': r'motus2[-_]stage1(?![.A-Za-z0-9_-])',
    'motubrain_base': r'motubrain2\.0[-_. ]base(?![.A-Za-z0-9_-])',
    'dots_tts': r'dots\.tts(?:\.edit)?(?![.A-Za-z0-9])',
    'mimo': r'mimo(?:[-_. ]?v?\d+(?:\.\d+)*)?',
    'hunyuan': r'(?:hunyuan(?:[-_. ]?(?:t1|a13b|large|turbo|lite|ocr|video|3d|v?\d+(?:\.\d+)*))?|hy[-_. ]?(?:[34]|mt\d+|nomas)(?:\.\d+)*|wemm[-_. ]video)',
    'ernie': r'ernie[-_. ]?v?\d+(?:\.\d+)*',
    'pangu': r'(?:openpangu|pangu[-_. ]?(?:ultra|pro|lite|alpha|α|v?\d+(?:\.\d+)*))',
    'kat': r'kat[-_. ](?:coder|dev|v?\d+(?:\.\d+)*)',
    'longcat': r'(?:longcat(?:[-_. ]?(?:next|v?\d+(?:\.\d+)*))?|meigen[-_. ]multitalk|opsd[-_. ]v|infinitetalk)',
    'meigen': r'(?:(?:meigen[-_.])?(?:multi[-_.]?talk|infinite[-_.]?talk|infinite[-_.]world)|opsd[-_.]v|posteromni[-_.]v?\d+(?:\.\d+)*)',
    'ling_ring': r'(?:(?:ling|ring)(?:[-_. ](?:flash|mini|linear|lite))?[-_. ]v?\d+(?:\.\d+)*|llada[-_. ]?v?\d+(?:\.\d+)*|singvl[-_. ]s\d+[-_. ]\d+b)',
    'kling_dub': r'(?:x[-_. ]dub|unityvideo|univideo|shotstream|svg[-_. ]t2i)',
    'openmoss': r'(?:mova[-_. ](?:360|480|720|1080)p|moss[-_. ](?:tts|audio[-_. ](?:4|8)b))',
    'paddleocr_vl': r'paddleocr[-_. ]vl[-_. ]\d+(?:\.\d+)*(?![.0-9])',
    'uitron': r'(?:uitron|mobiledreamer|omniactor)',
    'codefuse_cgm': r'codefuse[-_. ]cgm',
    'joyai': r'joyai[-_. ](?:image|video|llm|text|omni|math|vl|echo|ra)(?:[-_. ](?:edit|v?\d+(?:\.\d+)*))?',
}
# These generic/ambiguous terms are meaningful only in the curated model-card accounts.
MODEL_CARD_ONLY={'dexmal_dm1_flash_original','ubtech_thinker_original','deepglint_unime_original','deepglint_unidoc_original','lighton_ocr_original','miromind_thinker_original','youtu_vl_a4b_original','qwen4_35_original','hy4_flagship_original','hy4_flash_original','deepseek_flash1214_original','paddle_docbee_original','kling_robomaster_original','horizon_hwm0_original','paddle_formulanet_original','dexforce_unitas_original','longcat_lsa_original','ant_ling32_flash_original','baidu_unlimited_ocr_v1_original','sense_realita_v1_original','zyphra_zaya15_diffusion_original','seed_genfirst_original','ant_ming_image02_design_original','speechcolab_gigaspeech3_original','baidu_unlimited_svg_original','xlance_xturnix_original','google_magenta_mrt3_original','xlance_tiny_original','xlance_meanaudio_original','xlance_resonate_original','xiaomi_dasheng_adopted','xiaomi_dasheng_gen_original','x_lance_xlive_original','ant_ring_lite_initial','ant_ring_linear_original','longcat_20_original','gander_original','zai_ui2code_n_original','huawei_mantisv2_original','zai_glm5_reviewed','zai_cogvideox_reviewed','zai_cogview_reviewed','zai_glm_image_original','zai_glmtts_original','zai_scail2_original','step_nextstep11_original','step37_flash_original','huawei_tabby_original','huawei_unilat3d_original','damo_rynnworld_4d_original','damo_rynnworld_teleop_original','damo_worldvla_original','damo_rynnvla001_original','damo_rynnec_original','damo_rynnvalue_original','step_nextstep1_original','step5_preview_original','molinx_neso_original','damo_rynnvla_latent_original','damo_rynnworld_latent_original','damo_rynnvla002_original','damo_rynnbrain_original','damo_rynnbrain11_original','damo_rynnunify_original','damo_holoct_original','damo_lumos_1_original','damo_lumos_x_original','ant_ming_flash_omni_original','ant_ming_lite_uni_original','ant_ming_lite_omni_original','ant_zwz_initial_original','ant_ming_videomar_original','longcat_25_original','tencent_gae_d64_original','tencent_rolling_forcing_original','tencent_worldcrafter_base_original','ant_ming_uniaudio_original','tencent_hy_world2_original','tencent_worldplay_original','tencent_voyager_original','tencent_multics_original','kwaikolors_cotyle_original','horizon_uni3r_original','horizon_nodrift3r_original','tencent_looking_ahead_original','horizon_holobrain_original','horizon_holobrain05_original','horizon_cogwam_original','horizon_ego4wam_original','baidu_ernie_code_original','longcat_avatar_initial_original','baidu_nava_original','deepseek_dspark_original','longcat_video_original','longcat_video_avatar15_original','xiaomi_onevl_original','prism_hunyuan_original','omniweaving_original','longcat_image_original','dfly2_original','pacore_original','ovr_original','mt_forcing_original','step3_vl_original','qianfan_vl_original','qianfan_ocr_original','tailsteer_original','spark_wan_original','ernie_image_original','cubecomposer_original','nvcomposer_original','gencompositor_original','vast_edenlive_original','baidu_docparse_original','amphionlive_original','ant_zwz_sante_original','tele_robotics_original','keye_video_reasoning_original','keye_vl2_original','spark_tts_original','meituan_robotics0_original','kelix_aedit_original','onereason_original','ksa_original','ksa_v2_original','dasheng_audiogen_original','dreamx_creator_original','xing_audio_tools_original','kat_v1_original','kat_hipo_original','xing_audio_asr_original','longcat_audiodit2_original','vgr_searcher_original','aha_wam_original','wave0_original','xiaomi_xr1_original','vino_original','ervla_original','aura_original','wadi_original','meanvc_original','msvae_original','grow_wavcube_original','mundo_original','nexus_original','fvq_original','gstar_original','sjtu_sat_original','xiaomi_ev_original','xiaomi_world_original',
                 'xiaomi_driveva_original','hermes_original','hermes_plus_original'}
TERMS=re.compile(
    r'(?<![A-Za-z0-9])(?:large language models?|llms?|vision[- ]language models?|'
    r'youtu[- ]vl\s+2\.0:\s+unlocking native multimodal intelligence|'
    r'docprompt:\s+large[- ]scale continue pretrain for zero[- ]shot and few[- ]shot document question answering|'
    r'from relevance to utility:\s+rubric alignment in yuanbao search|'
    r'larf:\s+learning[- ]aligned reasoning framework for search relevance|'
    r'xembodied:\s+a foundation model with enhanced geometric|(?:xiaomi )?onevl:\s+one[- ]step latent reasoning|'
    r'prism:\s+dynamic sparse attention for native 2k|omniweaving:\s+towards unified video generation|longcat[-_]image technical report|'
    r'holobrain[- ]0(?:\.5)?\s+technical report|'
    r'ego4wam:\s+what matters when scaling|ernie[- ]code:\s+beyond english[- ]centric|ernie[- ]vilg:\s+unified generative pre[- ]training|cogwam:\s+aligning semantic cognition|auxiliary[- ]loss[- ]free load balancing strategy for mixture[- ]of[- ]experts|mhc:\s+manifold[- ]constrained hyper[- ]connections|conditional memory via scalable lookup:\s+a new axis of sparsity|'
    r'native audio[- ]visual alignment for generation|dspark:\s+confidence[- ]scheduled speculative decoding|unidrivevla:\s+unifying understanding, perception, and action planning|dfly2:\s+turbocharging long[- ]context|pacore:\s+learning to scale test[- ]time|open vision reasoner:\s+transferring linguistic|'
    r'mt[- ]forcing:\s+towards stable and consistent|step3[-_]vl[-_]10b\s+technical report|'
    r'qianfan[-_]vl:\s+domain[- ]enhanced|qianfan[-_]ocr:\s+a unified end[- ]to[- ]end|tailsteer:\s+trajectory[- ]tail steering|'
    r'sparkdiffusion:\s+mitigating the high[- ]sparsity trap|rola:\s+rotary[- ]positioned low[- ]rank|crossdistill:\s+balancing quality and diversity|ernie[-_ ]image technical report|'
    r'cubecomposer:\s+spatio[- ]temporal autoregressive|nvcomposer:\s+boosting generative novel view|gencompositor:\s+generative video compositing|'
    r'sgf\+:\s+decoupling gradient flows|self gradient forcing:\s+native long video|edenlive:\s+real[- ]time generative rendering|'
    r'telechat technical report|videoar:\s+autoregressive video|joyai[-_ ]retail[-_ ]vl(?![.A-Za-z0-9_-])|'
    r'eureka[-_ ]audio(?![.A-Za-z0-9_-])|moe adapter for large audio language models|groundingpi(?![.A-Za-z0-9_-])|groundanything(?![.A-Za-z0-9_-])|zoomlynx(?![.A-Za-z0-9_-])|codingdino(?![.A-Za-z0-9_-])|'
    r'unlimited ocr works 2(?![.0-9])|hpd[-_ ]parsing(?![.A-Za-z0-9_-])|p[-_ ]mtp:\s+efficient document parsing|'
    r'amphionlive(?![.A-Za-z0-9_-])|zooming without zooming v2(?![.0-9])|lingsante[-_ ]3\.1[-_ ]flash(?![.A-Za-z0-9_-])|realtime[-_ ]venus(?=:|$)|'
    r'smart:\s+zero-shot\s+sim-to-real|prts:\s+a\s+primitive|adversarial locomotion and motion imitation|timechat[-_ ]online(?![.A-Za-z0-9_-])|r1[-_ ]reward(?![.A-Za-z0-9_-])|assemlm:(?=\s+spatial)|'
    r'videotemp[-_ ]o3(?![.A-Za-z0-9_-])|thyme:\s+think\s+beyond\s+images|lightgts(?![.A-Za-z0-9_-])|rose:\s+register\s+assisted|spark[-_ ]audio[-_ ]1\.0(?![.0-9])|keye[-_ ]vl[-_ ]2\.0(?![.0-9])|spark[-_ ]tts(?![.A-Za-z0-9_-])|xiaomi[-_ ]tabldm(?![.A-Za-z0-9_-])|onelatent(?![.A-Za-z0-9_-])|c2t:\s+a\s+classifier[- ]based\s+tree|meituan[-_ ]robotics[-_ ]0(?![.A-Za-z0-9_-])|foley[-_ ]omni(?![.A-Za-z0-9_-])|anytalker(?![.A-Za-z0-9_-])|dasheng[-_ ]audiogen|omni[-_ ]?shot[-_ ]?cut|dreamx[-_ ]creator|foundation models?|language model training|(?:technical|system) report|'
    r'(?-i:HiPO)(?![.A-Za-z0-9_-])|xing[-_]audio(?:4\.0[-_]asr)?(?![.A-Za-z0-9_-])|videmo:\s+affective[- ]tree reasoning|infinite worlds with versatile interactions|geometric context transformer for streaming 3d reconstruction|reconsolidatable streaming 3d reconstruction|advancing open[- ]source world models|causal world modeling for robot control|masked depth modeling for spatial perception|unified structure generation for universal information extraction|persistent planar memory for video world models|tts[-_]prism:\s+a perceptual reasoning|vision pretraining for dense spatial perception|a pragmatic vla foundation model|from foundation to application:\s+improving vla models in practice|midashenglm[-_]spatial(?![.A-Za-z0-9_-])|milmmt[-_]46(?![.A-Za-z0-9_-])|scaling mixture[- ]of[- ]experts video pretraining for embodied intelligence|movieroll:\s+a systematic framework for rolling out long[- ]form videos|streamhoi:\s+interaction[- ]aware temporal memory adaptation|kling[-_]motioncontrol(?![.A-Za-z0-9_-])|domino:\s+decoupling causal modeling|longcat[-_]audiodit2(?![.A-Za-z0-9_-])|hyff(?![.A-Za-z0-9_-])|vgr[-_]searcher(?![.A-Za-z0-9_-])|aha[-_]wam(?![.A-Za-z0-9_-])|wave[-_]0(?![.A-Za-z0-9_-])|xiaomi[-_]robotics[-_]1(?![.A-Za-z0-9_-])|ervla(?![.A-Za-z0-9_-])|wavtts|agentdog2|agentdog[ -]1\.5|ui[- ]venus[- ]2|evocua|memocr|dllm[- ]agent|qwen|deepseek|nemotron|gemini|llama|mistral|minicpm|olmo|glm|kimi|seed[-. ]oss|gpt[-. ]oss|'
    + '|'.join(pattern for family,pattern in FAMILY_PATTERNS.items() if family not in MODEL_CARD_ONLY) + r')(?![A-Za-z0-9])', re.I)
ID=re.compile(r'\d{4}\.\d{4,5}')
# Curated official namespaces; these are discovery sources, never rank inputs.
ACCOUNTS = [
    ('原力灵机 Dexmal','Dexmal','dexmal_dm1_flash_original'),
    ('优必选','UBTECH-Robotics','ubtech_thinker_original'),
    ('格灵深瞳 DeepGlint','DeepGlint-AI','deepglint_unime_original'),
    ('格灵深瞳 DeepGlint','DeepGlint-AI','deepglint_unidoc_original'),
    ('LightOn','lightonai','lighton_ocr_original'),
    ('MiroMind','miromind-ai','miromind_thinker_original'),
    ('智谱','zai-org','zai_ui2code_n_original'),
    ('华为','paris-noah','huawei_mantisv2_original'),
    ('智谱','zai-org','zai_glm5_reviewed'),
    ('智谱','zai-org','zai_cogvideox_reviewed'),
    ('智谱','zai-org','zai_cogview_reviewed'),
    ('智谱','zai-org','zai_glm_image_original'),
    ('智谱','zai-org','zai_glmtts_original'),
    ('智谱','zai-org','zai_scail2_original'),
    ('阿里巴巴','Qwen','qwen4_35_original'),
    ('阿里巴巴','alibabagroup','spark_wan_original'),
    ('阿里巴巴','Alibaba-DAMO-Academy','damo_lumos_1_original'),
    ('阿里巴巴','Alibaba-DAMO-Academy','damo_lumos_x_original'),
    ('阿里巴巴','Alibaba-DAMO-Academy','damo_rynnworld_4d_original'),
    ('阿里巴巴','Alibaba-DAMO-Academy','damo_rynnworld_teleop_original'),
    ('阿里巴巴','Alibaba-DAMO-Academy','damo_worldvla_original'),
    ('阿里巴巴','Alibaba-DAMO-Academy','damo_rynnvla001_original'),
    ('阿里巴巴','Alibaba-DAMO-Academy','damo_rynnec_original'),
    ('阿里巴巴','Alibaba-DAMO-Academy','damo_rynnvalue_original'),
    ('阶跃星辰','stepfun-ai','step_nextstep1_original'),
    ('阶跃星辰','stepfun-ai','step5_preview_original'),
    ('阶跃星辰','stepfun-ai','step_nextstep11_original'),
    ('阶跃星辰','stepfun-ai','step37_flash_original'),
    ('华为','paris-noah','huawei_tabby_original'),
    ('华为','SmallGuanjun','huawei_unilat3d_original'),
    ('MolinX','molinx-ai','molinx_neso_original'),
    ('阿里巴巴','Alibaba-DAMO-Academy','damo_rynnvla_latent_original'),
    ('阿里巴巴','Alibaba-DAMO-Academy','damo_rynnworld_latent_original'),
    ('阿里巴巴','Alibaba-DAMO-Academy','damo_rynnvla002_original'),
    ('阿里巴巴','Alibaba-DAMO-Academy','damo_rynnbrain_original'),
    ('阿里巴巴','Alibaba-DAMO-Academy','damo_rynnbrain11_original'),
    ('阿里巴巴','Alibaba-DAMO-Academy','damo_rynnunify_original'),
    ('阿里巴巴','Alibaba-DAMO-Academy','damo_holoct_original'),
    ('百度','baidu','ernie_image_original'),
    ('百度','baidu','qianfan_vl_original'), # One representative per shared report.
    ('百度','baidu','qianfan_ocr_original'),
    ('商汤','sensenova','tailsteer_original'),
    ('商汤','sensenova','mt_forcing_original'),
    ('阶跃星辰','stepfun-ai','step3_vl_original'),
    ('阶跃星辰','stepfun-ai','pacore_original'),
    ('腾讯','tencent','hy4_flagship_original'),
    ('腾讯','tencent','hy4_flash_original'),
    ('腾讯','AngelSlim','dfly2_original'),
    ('小米','xiaomi-research','xiaomi_onevl_original'),
    ('腾讯','FrancisRing','prism_hunyuan_original'), # Linked by Tencent's official release.
    ('腾讯','tencent','omniweaving_original'),
    ('美团','meituan-longcat','longcat_lsa_original'),
    ('美团','meituan-longcat','longcat_20_original'),
    ('腾讯','Gander-Omni','gander_original'),
    ('X-LANCE','xcczach','xlance_xturnix_original'),
    ('Google DeepMind','google','google_magenta_mrt3_original'),
    ('百度','baidu','baidu_unlimited_svg_original'),
    ('百度','baidu','baidu_unlimited_ocr_v1_original'),
    ('商汤','sensenova','sense_realita_v1_original'),
    ('SpeechColab','Antares97','speechcolab_gigaspeech3_original'),
    ('字节跳动','ByteDance-Seed','seed_genfirst_original'),
    ('Zyphra','Zyphra','zyphra_zaya15_diffusion_original'),
    ('蚂蚁 inclusionAI','inclusionAI','ant_ling32_flash_original'),
    ('蚂蚁 inclusionAI','inclusionAI','ant_ming_image02_design_original'),
    ('X-LANCE','junxiliu','xlance_tiny_original'),
    ('X-LANCE','AndreasXi','xlance_meanaudio_original'),
    ('X-LANCE','AndreasXi','xlance_resonate_original'),
    ('小米','mispeech','xiaomi_dasheng_adopted'),
    ('小米','mispeech','xiaomi_dasheng_gen_original'),
    ('X-LANCE','HengtaoWu','x_lance_xlive_original'),
    ('蚂蚁 inclusionAI','inclusionAI','ant_ring_lite_initial'),
    ('蚂蚁 inclusionAI','inclusionAI','ant_ring_linear_original'), # One representative per shared Ring-linear report.
    ('美团','meituan-longcat','longcat_image_original'),
    ('美团','meituan-longcat','longcat_video_original'),
    ('美团','meituan-longcat','longcat_avatar_initial_original'),
    ('百度','baidu','baidu_nava_original'),
    ('地平线','HorizonRobotics','horizon_ego4wam_original'),
    ('地平线','HorizonRobotics','horizon_hwm0_original'),
    ('地平线','HorizonRobotics','horizon_cogwam_original'),
    ('地平线','HorizonRobotics','horizon_uni3r_original'),
    ('地平线','HorizonRobotics','horizon_nodrift3r_original'),
    ('腾讯','tencent','tencent_hy_world2_original'),
    ('腾讯','tencent','tencent_worldplay_original'),
    ('腾讯','tencent','tencent_voyager_original'),
    ('腾讯','TencentARC','tencent_multics_original'),
    ('腾讯','TencentARC','tencent_gae_d64_original'),
    ('腾讯','TencentARC','tencent_rolling_forcing_original'),
    ('腾讯','TencentARC','tencent_worldcrafter_base_original'),
    ('蚂蚁 inclusionAI','inclusionAI','ant_ming_uniaudio_original'),
    ('快手','Kwai-Kolors','kwaikolors_cotyle_original'),
    ('腾讯','TencentARC','tencent_looking_ahead_original'),
    ('地平线','HorizonRobotics','horizon_holobrain_original'),
    ('地平线','HorizonRobotics','horizon_holobrain05_original'),
    ('百度','luyaojie','baidu_cas_uie_original'),
    ('百度','ernie-research','baidu_ernie_code_original'),
    ('DeepSeek','deepseek-ai','deepseek_flash1214_original'),
    ('DeepSeek','deepseek-ai','deepseek_dspark_original'),
    ('美团','meituan-longcat','longcat_video_avatar15_original'),
    ('阶跃星辰','Kangheng','ovr_original'), # Original joint-project author namespace.
    ('腾讯','TencentARC','cubecomposer_original'),
    ('腾讯','TencentARC','nvcomposer_original'),
    ('腾讯','TencentARC','gencompositor_original'),
    ('VAST','VAST-AI','vast_edenlive_original'),
    ('百度','baidu','baidu_docparse_original'),
    ('百度','PaddlePaddle','paddle_formulanet_original'),
    ('百度','PaddleMIX','paddle_docbee_original'),
    ('快手','KlingTeam','kling_robomaster_original'),
    ('DexForce','RobbinWang123','dexforce_unitas_original'),
    ('百度','PaddlePaddle','baidu_docparse_original'),
    ('Amphion','AmphionLive','amphionlive_original'),
    ('蚂蚁 inclusionAI','inclusionAI','ant_zwz_sante_original'),
    ('蚂蚁 inclusionAI','inclusionAI','ant_ming_flash_omni_original'),
    ('蚂蚁 inclusionAI','inclusionAI','ant_ming_lite_uni_original'),
    ('蚂蚁 inclusionAI','inclusionAI','ant_ming_lite_omni_original'),
    ('蚂蚁 inclusionAI','inclusionAI','ant_zwz_initial_original'),
    ('蚂蚁 inclusionAI','inclusionAI','ant_ming_videomar_original'),
    ('美团','meituan-longcat','longcat_25_original'),
    ('中国电信','TeleEmbodied','tele_robotics_original'),
    ('快手','Kling-Keye-Official','keye_video_reasoning_original'),
    ('快手','Kling-Keye-Official','keye_vl2_original'),
    ('出门问问','SparkAudio','spark_tts_original'),
    ('美团','MeituanRobotics','meituan_robotics0_original'),
    ('快手','OpenOneRec','kelix_aedit_original'),
    ('快手','OpenOneRec','onereason_original'),
    ('快手','OpenOneRec','ksa_original'),
    ('快手','OpenOneRec','ksa_v2_original'),
    ('小米','mispeech','dasheng_audiogen_original'),
    ('高德','GD-ML','dreamx_creator_original'),
    ('中国电信','XingChen-AGI','xing_audio_tools_original'),
    ('快手','Kwaipilot','kat_v1_original'),
    ('快手','Kwaipilot','kat_hipo_original'),
    ('中国电信','XingChen-AGI','xing_audio_asr_original'),
    ('美团','meituan-longcat','longcat_audiodit2_original'),
    ('百度','XuejiFang','lewam_original'),
    ('美团','meituan-longcat','vgr_searcher_original'),
    ('百度','SereneC','aha_wam_original'),
    ('百度','KiyotakaWang','wave0_original'),
    ('小米','XiaomiRobotics','xiaomi_xr1_original'),
    ('快手','SOTAMak1r','vino_original'),
    ('网易有道','netease-youdao','confucius_r2t2_original'),
    ('小米','ERVLA','ervla_original'),
    ('小米','sharinka0715','xwam_original'),
    ('小米','QiweiLi','crosswam_original'),
    ('华为','aurateam','aura_original'),
    ('小米','QiweiLi','rotvla_original'),
    ('百度','gudaochangsheng','wadi_original'),
    ('腾讯','tencent','youtu_vl_a4b_original'),
    ('腾讯','tencent','wemm_omni_original'),
    ('ASLP','ASLP-lab','meanvc_original'),
    ('Soul App','ASLP-lab','sembridge_original'),
    ('ASLP','ASLP-lab','msvae_original'),
    ('蚂蚁 inclusionAI','inclusionAI','ant_video_original'),
    ('蚂蚁 inclusionAI','inclusionAI','ant_duo_original'),
    ('ACE Robotics','ACERobotics','ace_original'),
    ('腾讯','tencent','apexio_original'),
    ('腾讯','tencent','hy_embodied_original'),
    ('ObjectEye','JettZhou','physvlm_original'),
    ('快手','KlingTeam','timeple_original'),
    ('快手','SWivid','habibi_original'),
    ('上海人工智能实验室','OpenDFM','matverse_original'),
    ('X-LANCE','XRXRX','xvoice_original'),
    ('X-LANCE','QingyuLiu1','clf5_v2_original'),
    ('X-LANCE','QingyuLiu1','clf5_v1_original'),
    ('OpenDFM','OpenDFM','chemdfm_r_original'),
    ('腾讯','yhaha','grow_wavcube_original'),
    ('快手','KlingTeam','memflow_original'),
    ('X Square Robot','x-square-robot','wall_oss_05'),
    ('腾讯','yuyangalin','imagewam_original'),
    ('腾讯','hetolin','posevla_original'),
    ('X Square Robot','x-square-robot','xtokenizer_original'),
    ('ACE Robotics','Luo-Yihang','mundo_original'),
    ('ACE Robotics','ACERobotics','puffin_original'),
    ('OpenDriveLab','OpenDriveLab-org','nexus_original'),
    ('美团','hustvl','fvq_original'),
    ('美团','DAGroup-PKU','gstar_original'),
    ('OpenDriveLab','unknownuser6666','r2se_original'),
    ('小米','ZhengYinan2001','hdp_original'),
    ('AnyScale AI','rethinklab','drive_moe_original'),
    ('小米','poleyzdk','xiaomi_ev_original'),
    ('小米','owl10','xiaomi_vla_original'),
    ('小米','tz2026','xiaomi_world_original'),
    ('小米','mengmengliu1998','xiaomi_driveva_original'),
    ('Mach Drive','LMD0311','hermes_original'),
    ('Afari Intelligent Drive','H-EmbodVis','hermes_plus_original'),
    ('美团','zhihefang','meituan_luve_original'),
    ('阿里 Qwen','Qwen','qwen_web_pe'),
    ('上海人工智能实验室','axiong','pmc_llama'),
    ('上海人工智能实验室','chaoyi-wu','radfm'),
    ('上海人工智能实验室','xmcmic','medvint_td'),
    ('上海人工智能实验室','Henrychur','mmed_original'),
    ('中国移动（与上海交大联合）','Henrychur','mmed_ins_original'),
    ('上海人工智能实验室','zzh99','sjtu_sat_original'),
    ('上海人工智能实验室','haoningwu','sjtu_mrgen_original'),
    ('东风汽车（与华中科技大学联合）','H-EmbodVis','simwam_original'),
    ('阿里 Qwen','Qwen','qwen_omni_original'),
    ('阿里 Qwen','Qwen','qwen_speech_original'),
    ('阿里 Qwen','Qwen','qwen_world_original'),
    ('穹彻智能（Noematrix）','FreDERicia','swam_release'),
    ('上海人工智能实验室','General-Medical-AI','unimedvl'),
    ('上海创智学院 GAIR','nex-agi','nex_n3_base'),
    ('上海人工智能实验室','internlm','sage_med_preview'),
    ('上海人工智能实验室','internlm','sage_flash'),
    ('上海创智学院 GAIR','OctoThinker','octothinker_short'),
    ('上海创智学院 GAIR','davinci-prover','davinci_prover'),
    ('上海创智学院 GAIR','SII-GAIR-NLP','sii_gair_base'),
    ('上海创智学院 GAIR','GAIR','sii_gair_dev'),
    ('上海人工智能实验室','ArchSpace-Collection','ncp_archpreview'),
    ('上海人工智能实验室','internlm','atria_dawn_preview'),
    ('Sand.ai','sand-ai','sand_magi'),
    ('MBZUAI IFM','IFM','ifm_pan'),
    ('MBZUAI IFM','IFM','ifm_k2_horizon'),
    ('本智激活（Tiiny AI）','Tiiny','tiiny_smallthinker'),
    ('NVIDIA','Efficient-Large-Model','nvidia_longlive'),
    ('快手','KlingTeam','kling_world_releases'),
    ('快手','KlingTeam','kling_media_releases'),
    ('蚂蚁灵波','robbyant','robbyant_lingbot_first_generation'),
    ('小米','XiaomiMiMo','xiaomi_mimo_asr_original'),
    ('蚂蚁灵波','Robbyant-Research','robbyant_ppmem_original'),
    ('小米','xiaomi-research','xiaomi_tts_prism_original'),
    ('蚂蚁灵波','robbyant','robbyant_lingbot_vision_vla'),
    ('小米','mispeech','xiaomi_dasheng_spatial'),
    ('蚂蚁灵波','robbyant','robbyant_lingbot_video'),
    ('蚂蚁灵波','robbyant','robbyant_lingbot_world_map'),
    ('小米','xiaomi-research','xiaomi_milmmt_originals'),
    ('VoxDance Lab','VoxDance-Lab','voxmel'),
    ('小米','XiaomiRobotics','xiaomi_robotics_u'),
    ('上海人工智能实验室','Alpha-VLLM','lumina_dimoo'),
    ('蚂蚁 inclusionAI','inclusionAI','llada_uni'),
    ('上海人工智能实验室','AI45Research','agentdog_2'),
    ('上海人工智能实验室','ninty-seven','stepguard'),
    ('蚂蚁 inclusionAI','inclusionAI','ant_llada_ui_image_venus'),
    ('上海人工智能实验室','AI45Research','agentdog_15'),
    ('美团','meituan','meituan_agent'),
    ('商汤','sensenova','looped_dit'),
    ('美团','meituan-longcat','longcat_prover'),
    ('美团','meituan-longcat','longcat_audiodit'),
    ('美团','meituan-longcat','longcat_lite'),
    ('中国电信','XingChen-AGI','xing_teleocr'),
    ('腾讯','Yuanbao-Search','yuanbao_reranker'),
    ('腾讯','tencent','yuanbao_reranker_v15_original'),
    ('BOSS直聘','Nanbeige','nanbeige_43_original'),
    ('BOSS直聘','Nanbeige','nanbeige_early_originals'),
    ('腾讯','kailinjiang','adatutorank_original'), # The company project links the original author namespace.
    ('Soul App','Soul-AILab','soulx_media'),
    ('Soul App','Soul-AILab','soul_sac_original'),
    ('京东','Echo-Team','echo_wm'),
    ('Soul App','Soul-AILab','soulx_speech'),
    ('京东','Echo-Team','echo_infinity'),
    ('小米','xiaomi-research','xiaomi_seerray'),
    ('高德','acvlab','abot_ocr'),
    ('美团','meituan-longcat','longcat_avatar'),
    ('华为','Team-ACE','toolace'),
    ('腾讯','Team-ACE','envace'),
    ('商汤','sensenova','sensenova_u'),
    ('微软研究院','microsoft','mage'),
    ('米哈游','THUSI-Lab','gamescaling'),
    ('高德','acvlab','abot_world_iris'),
    ('生数科技','GensPI','motubrain_base'),
    ('生数科技','GensPI','vidu_s3'),
    ('生数科技','motus-robotics','motus2_stage1'),
    ('小红书','dots-studio','dots_tts'),
    ('小米','XiaomiMiMo','mimo'), ('腾讯','tencent','hunyuan'),
    ('百度','baidu','ernie'), ('百度','PaddlePaddle','paddleocr_vl'), ('华为','openpangu','pangu'),
    ('快手','Kwaipilot','kat'), ('快手','KlingTeam','kling_dub'), ('美团','meituan-longcat','longcat'),
    ('美团','MeiGen-AI','meigen'), ('美团','UITron-hub','uitron'),
    ('蚂蚁 inclusionAI','inclusionAI','ling_ring'),
    ('模思智能','OpenMOSS-Team','openmoss'),
    ('蚂蚁 CodeFuse','codefuse-ai','codefuse_cgm'),
    ('京东','jdopensource','joyai'),
]
# Exact, model-specific official repositories. Not an org-wide search.
GITHUB_REPOS = [
    ('腾讯','Tencent-Hunyuan/Hyra-results'),
    ('腾讯','Tencent-Hunyuan/Hy3'),
    ('小米','XiaomiMiMo/MiMo-V2-Flash'),
    ('美团','meituan-longcat/LongCat-2.0'),
    ('蚂蚁 inclusionAI','inclusionAI/Ling-V2'),
    ('蚂蚁 inclusionAI','inclusionAI/Ring-V2'),
    ('京东','jd-opensource/JoyAI-Video-Edit'),
]
MODEL_ID=re.compile(r'[A-Za-z0-9_.-]{1,140}/[A-Za-z0-9_.-]{1,200}')
ARTIFACT=re.compile(
    r'(?:[-_](?:gguf|int[248]|fp[348]|nvfp4|awq|gptq|bnb|bitsandbytes|mlx|onnx|diffusers|comfyui|'
    r'w[248]a[12468]+|q[2-8](?:[_-][a-z0-9]+)*))(?:$|[-_])',re.I)
PRECISION_SUFFIX=re.compile(r'[-_]bf16$',re.I)
CARD_SUFFIX=re.compile(r'[-_](?:instruct|chat|sft|it)$',re.I)
RELEASE_TAG=re.compile(r'[A-Za-z0-9][A-Za-z0-9._-]{0,119}')
RELEASE_MAINTENANCE=re.compile(
    r'\b(?:sdk|docker|cli|client|docs?|documentation|readme|fix|bugfix|patch|'
    r'example|examples|inference server|tooling|vllm|sglang)\b', re.I)

def load_json_list(url, limit, timeout=12, *, accept='application/json'):
    req=Request(url,headers={'User-Agent':'llm-tutor-rank-public-feed/2','Accept':accept})
    with urlopen(req,timeout=timeout) as response:
        body=response.read(limit+1)
    if len(body)>limit:
        raise ValueError('oversized feed')
    data=json.loads(body)
    if not isinstance(data,list):
        raise ValueError('invalid feed')
    return data

def load_models(account):
    q=urlencode(dict(author=account,sort='createdAt',direction=-1,limit=30))
    return load_json_list('https://huggingface.co/api/models?'+q,2_000_000)

def load_releases(repo):
    if repo not in {name for _, name in GITHUB_REPOS}:
        raise ValueError('not an allowlisted repository')
    return load_json_list('https://api.github.com/repos/'+repo+'/releases?per_page=10',
                          1_000_000,accept='application/vnd.github+json')

def recent_stamp(value, now):
    if not isinstance(value,str):
        return None
    try:
        stamp=datetime.fromisoformat(value.replace('Z','+00:00'))
    except ValueError:
        return None
    if stamp.utcoffset() is not None and now-timedelta(days=45)<=stamp<=now+timedelta(days=1):
        return stamp.astimezone(timezone.utc)
    return None

def model_group(name):
    """Group terminal presentation flavors and BF16 siblings, not model stages, sizes or versions."""
    return re.sub(r'[-_]+','-',CARD_SUFFIX.sub('',PRECISION_SUFFIX.sub('',name))).casefold()

def select_models(entries, vendor, account, family, now):
    grouped={}
    for row in entries:
        if not isinstance(row,dict): continue
        k=row.get('id') or row.get('modelId')
        if not isinstance(k,str) or not MODEL_ID.fullmatch(k): continue
        owner,name=k.split('/',1)
        if owner.casefold()!=account.casefold() or row.get('private') or row.get('disabled'): continue
        # Dedicated routes verify these model cards; do not re-admit derivatives
        # through the broad LongCat prefix or let them crowd out other series.
        if family=='kat' and re.match(r'kat[-_]v1[-_]40b(?:$|[-_.])',name,re.I): continue
        if family=='longcat' and re.match(r'longcat[-_](?:audiodit|flash[-_]lite|2\.5(?=$|[-_.]))',name,re.I): continue
        if family=='ling_ring' and re.match(r'llada2\.0[-_]uni',name,re.I): continue
        # The JD namespace also carries previews and evaluation artifacts.
        # A preview is a valid lead only until the same model's full card exists.
        if family=='joyai' and re.search(r'(?:^|[-_.])(?:benchmark|bench|eval|dataset)(?:$|[-_.])',name,re.I): continue
        if not re.match(FAMILY_PATTERNS[family]+r'(?=$|[-_.])',name,re.I) or ARTIFACT.search(name): continue
        stamp=recent_stamp(row.get('createdAt'),now)
        if stamp is None: continue
        group=model_group(name)
        is_jd_preview=family=='joyai' and group.endswith('-preview')
        if is_jd_preview: group=group.removesuffix('-preview')
        # Prefer the full JD card, then the canonical card over a formatting sibling.
        priority=(not is_jd_preview,PRECISION_SUFFIX.search(name) is None,CARD_SUFFIX.search(name) is None,stamp,k.casefold(),k)
        card=dict(vendor=vendor,title=name,url='https://huggingface.co/'+k,date=stamp.date().isoformat())
        old=grouped.get(group)
        if old is None:
            grouped[group]=(stamp,priority,card)
        else:
            best_priority,best_card=(priority,card) if priority>old[1] else old[1:]
            grouped[group]=(max(stamp,old[0]),best_priority,best_card)
    return [card for _,_,card in sorted(grouped.values(),key=lambda x:(x[0],x[2]['title'].casefold()),reverse=True)[:2]]

def select_releases(entries, vendor, repo, now):
    found={}
    url_prefix=f'https://github.com/{repo}/releases/tag/'
    model=repo.split('/',1)[1]
    for row in entries:
        if not isinstance(row,dict) or row.get('draft') or row.get('prerelease'): continue
        tag=row.get('tag_name')
        if not isinstance(tag,str) or not RELEASE_TAG.fullmatch(tag): continue
        url=url_prefix+tag
        if not isinstance(row.get('html_url'),str) or row['html_url']!=url: continue
        label=row.get('name') or tag
        if not isinstance(label,str): continue
        label=' '.join(label.split())[:180]
        if not label or RELEASE_MAINTENANCE.search(label) or ARTIFACT.search('-'+tag): continue
        if repo=='Tencent-Hunyuan/Hyra-results':
            # HyFF's weights can be added to an existing release tag. Use only
            # recognized, successfully uploaded original weights as the date signal.
            if tag=='hyeeg-weights':
                weight_pattern=r'hyeeg-(?:small|base|large)\.safetensors'
            elif tag=='hypde-weights':
                weight_pattern=r'model\.safetensors'
            elif re.fullmatch(r'hyff-v\d+\.\d+\.\d+',tag,re.I):
                weight_pattern=r'hyff-(?:mat|mol)-(?:pro|flash)-weights\.safetensors'
            else:
                continue
            assets=row.get('assets')
            if not isinstance(assets,list): continue
            stamps=[recent_stamp(a.get('created_at'),now) for a in assets
                    if isinstance(a,dict) and a.get('state')=='uploaded'
                    and isinstance(a.get('size'),int) and a['size']>0
                    and re.fullmatch(weight_pattern,str(a.get('name')),re.I)]
            stamp=max((dt for dt in stamps if dt is not None),default=None)
        else:
            stamp=recent_stamp(row.get('published_at'),now)
        if stamp is None: continue
        title=label if model.casefold() in label.casefold() else f'{model} · {label}'
        card=dict(vendor=vendor,title=title,url=url,date=stamp.date().isoformat())
        if url not in found or stamp>found[url][0]:
            found[url]=(stamp,card)
    return [card for _,card in sorted(found.values(),key=lambda x:(x[0],x[1]['url']),reverse=True)[:2]]

def scan_sources(sources, loader, selector, now, namespace):
    """Download each endpoint once, then apply each curated filter separately."""
    sources=list(sources)
    endpoints=list(dict.fromkeys(src for _,src,*_ in sources))
    def load(source):
        try:
            return loader(source)
        except (OSError, ValueError) as e:
            print(f'::warning::{namespace} feed unavailable for {source}: {str(e)[:150]}')
            return None
    with ThreadPoolExecutor(max_workers=4) as pool:
        feeds=dict(zip(endpoints,pool.map(load,endpoints)))
    failed={src for src,feed in feeds.items() if feed is None}
    cards=[]
    for vendor,source,*args in sources:
        if feeds[source] is None:
            continue
        try:
            cards.extend(selector(feeds[source],vendor,source,*args,now))
        except (OSError,ValueError) as e:
            print(f'::warning::{namespace} filter failed for {source}: {str(e)[:150]}')
            failed.add(source)
    return cards,[source for source in endpoints if source in failed]

# First public full-weight uploads verified against immutable trees. These are
# discovery-only leads; repository creation can precede the real weight release.
# Never derive a release date from lastModified or README-only changes.
MODEL_UPLOAD_PINS = (
    ('腾讯', 'tencent/Youtu-VL-A4B-Base', '2026-12-15T07:48:06Z', '9e2570378cb49ec2c16820834412ba4d1da20b66'),
)


def scan_model_cards(now):
    cards,failures=scan_sources(ACCOUNTS,load_models,select_models,now,'Hugging Face model card')
    # Multiple approved namespaces may mirror the same vendor's model. Keep
    # variants with distinct sizes/versions, and prefer the plain card.
    unique={}
    owners={}
    for i,(vendor,account,_) in enumerate(ACCOUNTS):
        owners.setdefault((vendor,account.casefold()),i)
    def priority(card):
        title=card['title']
        account=card['url'].removeprefix('https://huggingface.co/').split('/',1)[0].casefold()
        family=ACCOUNTS[owners[(card['vendor'],account)]][2]
        # Prefer the family-specific original account over the broad vendor feed.
        return (not PRECISION_SUFFIX.search(title),not CARD_SUFFIX.search(title),
                family=='meigen',card['date'],-owners[(card['vendor'],account)])
    for card in cards:
        vendor,title=card['vendor'],card['title']
        group=model_group(title)
        if vendor=='美团':
            base=group.removeprefix('meigen-')
            group=re.sub(r'^(infinite|multi)-talk(?=$|-)',r'\1talk',base)
        key=vendor,group
        if key not in unique or priority(card)>priority(unique[key]):
            unique[key]=card
    for vendor, model, uploaded_at, revision in MODEL_UPLOAD_PINS:
        stamp = recent_stamp(uploaded_at, now)
        if stamp is None or stamp > now:
            continue
        _, title = model.split('/', 1)
        unique[vendor, model_group(title)] = dict(
            vendor=vendor, title=title, url=f'https://huggingface.co/{model}/tree/{revision}',
            date=stamp.date().isoformat(),
        )
    return list(unique.values()),failures

def github_release_rate_limited(error):
    if not isinstance(error, HTTPError):
        return False
    if error.code == 429:
        return True
    if error.code != 403:
        return False
    headers = error.headers or {}
    return (str(headers.get('X-RateLimit-Remaining', '')).strip() == '0'
            or bool(headers.get('Retry-After'))
            or 'rate limit' in str(error.reason).casefold())


def scan_model_releases(now):
    # All seven release feeds share api.github.com. Stop this run on an
    # explicit shared rate limit rather than sending more requests to it.
    cards, failures = [], []
    repos = list(GITHUB_REPOS)
    for i, (vendor, repo) in enumerate(repos):
        try:
            feed = load_releases(repo)
            cards.extend(select_releases(feed, vendor, repo, now))
        except (OSError, ValueError) as error:
            print(f'::warning::GitHub model release feed unavailable for {repo}: {str(error)[:150]}')
            failures.append(repo)
            if github_release_rate_limited(error):
                skipped = [name for _, name in repos[i+1:]]
                failures.extend(skipped)
                if skipped:
                    print(f'::warning::Skipped {len(skipped)} remaining GitHub model release feeds after rate limit')
                break
    return cards, failures

def load_day(day):
    q=urlencode(dict(date=day,p=0,limit=100,sort='publishedAt'))
    req=Request('https://huggingface.co/api/daily_papers?'+q,headers={'User-Agent':'llm-tutor-rank-public-feed/1','Accept':'application/json'})
    with urlopen(req,timeout=20) as f:
        body=f.read(20_000_001)
    if len(body)>20_000_000: raise ValueError('oversized paper feed')
    rows=json.loads(body)
    if not isinstance(rows,list) or any(not isinstance(r,dict) or not isinstance(r.get('paper'),dict) for r in rows):
        raise ValueError('unexpected Daily Papers response')
    return rows

def scan_papers(now):
    feeds=[]
    failures=[]
    for i in range(7):
        day=(now.date()-timedelta(days=i)).isoformat()
        try:
            feeds.append(load_day(day))
        except (OSError,ValueError) as e:
            print(f'::warning::Daily Papers unavailable for {day}: {str(e)[:150]}')
            failures.append(day)
            if isinstance(e, HTTPError) and e.code == 429:
                # All seven dates use the same rate-limited endpoint. Do not
                # retry it in this run; keep the remaining dates unavailable.
                failures.extend((now.date()-timedelta(days=j)).isoformat()
                                for j in range(i+1, 7))
                break
    if not feeds:
        raise ValueError('all Daily Papers dates failed; keeping previous snapshot')
    return feeds,failures

def select(feeds,known):
    found={}
    for feed in feeds:
        for row in feed:
            p=row['paper']; k=p.get('id'); title=p.get('title') or row.get('title')
            if not isinstance(k,str) or not ID.fullmatch(k) or k in known or k in found or not isinstance(title,str): continue
            title=' '.join(title.split())[:320]
            if not TERMS.search(title): continue
            found[k]=dict(title=title,url='https://arxiv.org/abs/'+k)
    return list(found.values())[:50]

def main():
    a=argparse.ArgumentParser()
    a.add_argument('--fixture',type=Path,help='local JSON test data: a list of daily response lists')
    a.add_argument('--output',type=Path,default=ROOT/'update-data.js')
    a.add_argument('--known-ids',type=Path,default=ROOT/'known-ids.json')
    args=a.parse_args(); now=datetime.now(timezone.utc)
    feeds,paper_failures=(json.loads(args.fixture.read_text()),[]) if args.fixture else scan_papers(now)
    known=set(json.loads(args.known_ids.read_text(encoding='utf-8')))
    cards,failures=([],[]) if args.fixture else scan_model_cards(now)
    releases,release_failures=([],[]) if args.fixture else scan_model_releases(now)
    update=dict(checkedAt=now.isoformat(),items=select(feeds,known),paperSourceFailures=paper_failures,
                modelCards=cards,modelSources=len(ACCOUNTS) if not args.fixture else 0,
                modelSourceFailures=list(dict.fromkeys(vendor for vendor,account,_ in ACCOUNTS if account in failures)),
                modelReleases=releases,modelReleaseSources=len(GITHUB_REPOS) if not args.fixture else 0,
                modelReleaseSourceFailures=release_failures)
    tmp=args.output.with_suffix('.tmp')
    tmp.write_text('window.RANK_UPDATE = '+json.dumps(update,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8')
    tmp.replace(args.output); print(f"候选线索：{len(update['items'])} 条（未计分）")
if __name__=='__main__': main()




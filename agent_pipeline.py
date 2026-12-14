"""MAE multi-stage content workflow.

These are local orchestration agents, not independent hosted AI models.
They coordinate the existing generator and validate its output without
claiming to render video or publish to social platforms.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

import generator


AGENT_STAGES = [
    {"id": "story", "name": "Hikâye Ajanı", "task": "Brief ve kanon kontrolü"},
    {"id": "script", "name": "Senaryo Ajanı", "task": "60 saniyelik altı sahne"},
    {"id": "visual", "name": "Görsel Ajanı", "task": "Sahne görsel komutları"},
    {"id": "motion", "name": "Animasyon Ajanı", "task": "Hareket komutları"},
    {"id": "voice", "name": "Ses Ajanı", "task": "Seslendirme metni ve zamanlama"},
    {"id": "quality", "name": "Kalite Ajanı", "task": "Yapı ve süreklilik denetimi"},
    {"id": "social", "name": "Yayın Hazırlık Ajanı", "task": "Platform metinleri ve çıktı paketi"},
]


def _quality_check(package: dict[str, Any], brief: dict[str, Any]) -> list[str]:
    problems: list[str] = []
    scenes = package.get("scenes")
    if not isinstance(scenes, list) or len(scenes) != 6:
        problems.append("Bölüm tam altı sahneden oluşmuyor.")
        return problems
    required = ("time", "purpose", "action", "visual_prompt", "animation_prompt", "voiceover")
    for index, scene in enumerate(scenes, 1):
        if not isinstance(scene, dict):
            problems.append(f"{index}. sahne geçerli bir nesne değil.")
            continue
        missing = [key for key in required if not isinstance(scene.get(key), str) or not scene[key].strip()]
        if missing:
            problems.append(f"{index}. sahnede eksik alanlar: {', '.join(missing)}.")
    if package.get("duration_seconds") != 60:
        problems.append("Bölüm süresi 60 saniye olarak ayarlanmamış.")
    if "şablon modu kanonu otomatik yorumlamaz" in str(package.get("continuity_note", "")).lower():
        problems.append("Ücretsiz şablon modu hikâyeyi yaratıcı biçimde genişletmez; bu çıktı tam senaryo değil, üretim taslağıdır.")
    social = package.get("social", {})
    for platform in ("youtube", "tiktok", "instagram"):
        item = social.get(platform) if isinstance(social, dict) else None
        if not isinstance(item, dict) or not item.get("title") or not item.get("description"):
            problems.append(f"{platform} paylaşım metni eksik.")
    # Warn rather than silently rewriting canon: model output needs human approval.
    canon = " ".join((brief.get("characters", ""), brief.get("lore", ""), brief.get("constraints", "")))
    if not canon.strip():
        problems.append("Hikâye incili boş; süreklilik güvenilir biçimde doğrulanamaz.")
    return problems


def run_episode_workflow(payload: dict[str, Any], config: dict[str, str]) -> dict[str, Any]:
    """Run the current generation engine through named, inspectable stages."""
    brief = generator.validate_request(payload)
    package = generator.generate_package(brief, config)
    issues = _quality_check(package, brief)

    # Keep this report transparent: the local template mode is not a video model.
    report = {
        "workflow": "mae_multi_agent_v1",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "agents": [
            {**stage, "status": "warning" if stage["id"] == "quality" and issues else "completed"}
            for stage in AGENT_STAGES
        ],
        "quality": {
            "passed": not issues,
            "warnings": issues,
            "human_review_required": True,
        },
        "capabilities": {
            "script": True,
            "scene_prompts": True,
            "voiceover_text": True,
            "social_copy": True,
            "video_rendering": False,
            "audio_synthesis": False,
            "auto_publishing": False,
        },
    }
    package["automation"] = report
    return package

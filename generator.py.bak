import json
import urllib.error
import urllib.request


IDEA_ANGLES = (
    ("Gizem", "Ana karakterler, {hook} ile bağlantılı bir ipucunun peşine düşer."),
    ("Karakter anı", "Küçük bir anlaşmazlık, {hook} çevresinde beklenmedik bir dayanışmaya dönüşür."),
    ("Hareket", "{hook} sırasında ortaya çıkan bir engel, ekibi yaratıcı bir çözüm bulmaya zorlar."),
)

SCENE_BEATS = (
    ("Açılış", "Merak uyandıran bir görüntüyle dünyaya giriş"),
    ("İpucu", "Sorunu veya hedefi görünür kılan küçük bir işaret"),
    ("Karar", "Karakterlerin harekete geçme anı"),
    ("Engel", "Planı zorlaştıran, şiddet içermeyen bir aksilik"),
    ("Dönüş", "Karakterlerin bildiklerini kullanarak bulduğu çözüm"),
    ("Kapanış", "Duygusal bir tamamlanış ve yeni bölüme açık kapı"),
)

SYSTEM_PROMPT = """Sen MAE'nin Türkçe anime içerik asistanısın. Her zaman doğal Türkçe yaz.
Verilen hikâye incilindeki olayları, karakter özelliklerini ve kısıtları koru.
Verilmemiş geçmiş, güç, ilişki veya dünya bilgisi uydurma; belirsiz noktaları
genel bırak ve continuity_note alanında belirt. Çıktıda yalnızca istenen JSON'u
ver. Senaryo toplamda yaklaşık 60 saniye ve altı sahne olmalı.
"""


def _text(value, label, max_length=4000):
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError(f"{label} metin olmalı.")
    value = value.strip()
    if len(value) > max_length:
        raise ValueError(f"{label} en fazla {max_length} karakter olabilir.")
    return value


def validate_request(payload):
    if not isinstance(payload, dict):
        raise ValueError("İstek gövdesi JSON nesnesi olmalı.")
    return {
        "concept": _text(payload.get("concept"), "Bölüm fikri", 500),
        "characters": _text(payload.get("characters"), "Karakterler", 2000),
        "lore": _text(payload.get("lore"), "Hikâye sürekliliği", 4000),
        "constraints": _text(payload.get("constraints"), "Dikkat edilecekler", 1000),
        "tone": _text(payload.get("tone"), "Anlatım tonu", 80) or "Sıcakkanlı ve merak uyandırıcı",
    }


def generate_ideas(payload):
    data = validate_request(payload)
    hook = data["concept"] or "hikâye evrenindeki küçük bir değişiklik"
    if data["characters"]:
        cast = data["characters"].splitlines()[0].strip()
        hook = f"{cast} ve {hook}"
    return {
        "ideas": [
            {"title": f"{label}: {hook[:72]}", "summary": description.format(hook=hook)}
            for label, description in IDEA_ANGLES
        ],
        "continuity_note": (
            "Bu depoda MAE anime kanonu bulunmadığından fikirler genel tutuldu. "
            "Karakterleri ve hikâye incilini ekleyerek sürekliliği koruyun."
            if not data["lore"] and not data["characters"]
            else "Fikirler yalnızca bu istekte verilen MAE bilgilerine dayanır."
        ),
    }


def _template_package(payload):
    data = validate_request(payload)
    concept = data["concept"] or "MAE evreninde küçük ama anlamlı bir keşif"
    characters = data["characters"].splitlines() if data["characters"] else []
    character_entries = [name.strip() for name in characters if name.strip()]
    character = character_entries[0] if character_entries else "ana karakter"
    for separator in ("—", ":", "|"):
        character = character.split(separator, 1)[0].strip()
    character_ref = ", ".join(character_entries)
    if not character_ref:
        character_ref = "MAE hikâye incilinde tanımlanacak ana karakter"

    actions = (
        f"{character}, {concept} ile ilgili bir ayrıntı fark eder.",
        "Yakındaki bir işaret, keşfin yönünü değiştirir.",
        f"{character}, bildiği bir yöntemi deneyerek ilk adımı atar.",
        "Küçük bir aksilik, ekibin birlikte düşünmesini gerektirir.",
        "Ekip, ipuçlarını birleştirip basit ve tutarlı bir çözüm bulur.",
        "Çözümün ardından yeni bir ayrıntı, sonraki bölüm için merak bırakır.",
    )
    narration = (
        f"Her şey, {concept} ile ilgili sıradan görünen küçücük bir ayrıntıyla başladı. {character} bunun neden önemli olduğunu henüz bilmiyordu.",
        "İlk bakışta önemsizdi; ama aynı işaret bir kez daha karşısına çıktı. Bu kez onu görmezden gelmek sandığından daha zordu.",
        f"{character}, bildiklerini hatırlayıp ilk adımı attı. Bazen doğru soruyu sormak, cevabı bulmanın yarısıdır.",
        "Plan tam yolunda gidiyor derken küçük bir aksilik çıktı. Neyse ki bu kez kimse tek başına çözmek zorunda değildi.",
        "Herkes kendi ipucunu paylaştı ve parçalar sonunda birleşti. Birlikte düşününce çözüm, beklediklerinden daha yakındı.",
        "Gizem şimdilik çözülmüştü; geriye güzel bir anı kaldı. Ama o son ayrıntı, yeni bir hikâyenin kapısını aralıyordu.",
    )
    scenes = []
    for index, ((beat, _), action, voiceover) in enumerate(zip(SCENE_BEATS, actions, narration)):
        start = index * 10
        end = start + 10
        scenes.append({
            "time": f"{start // 60:02d}:{start % 60:02d}–{end // 60:02d}:{end % 60:02d}",
            "purpose": beat,
            "visual_prompt": (
                f"2D anime estetiği; {action} Karakter referansı: {character_ref}. "
                "Önceki sahnelerle aynı karakter tasarımı, kıyafet ve renk paleti; "
                "sinematik kadraj, okunaklı siluet, 9:16 dikey kompozisyon."
            ),
            "animation_prompt": (
                "Yumuşak kamera hareketi, doğal göz kırpma ve saç/kumaş ikincil hareketi; "
                "tek net aksiyon, akıcı geçiş, yüz ve karakter tasarımını sahneler boyunca koru."
            ),
            "action": action,
            "voiceover": voiceover,
        })

    title = concept[:90]
    return {
        "title": title,
        "logline": f"{character}, {concept} çevresindeki küçük bir gizemi çözerken ekip çalışmasının değerini keşfeder.",
        "duration_seconds": 60,
        "continuity_note": (
            "Kanon bilgisi girilmedi; olaylar genel/yer tutucu tutuldu."
            if not data["lore"] and not characters
            else "Ücretsiz şablon modu kanonu otomatik yorumlamaz veya doğrulamaz. "
            "Verilen karakter adı kullanıldı; olayları ve kısıtları yayın öncesi MAE kanonuna göre kontrol et."
        ),
        "scenes": scenes,
        "voiceover": "\n".join(f"{scene['time']} — {scene['voiceover']}" for scene in scenes),
        "social": {
            "youtube": {
                "title": f"{title} | MAE Anime Kısa Bölüm",
                "description": f"{title} — MAE evreninden 1 dakikalık Türkçe anime bölüm taslağı.\n\n{data['tone']} anlatımla hazırlanan bu hikâyede: {concept}\n\n#Anime #Türkçe #MAE",
            },
            "tiktok": {
                "title": title,
                "description": f"{concept} için 1 dakikalık anime hikâyesi ✨ #Anime #MAE #Keşfet",
            },
            "instagram": {
                "title": title,
                "description": f"{concept} — MAE evreninden kısa bir anime anı. Devamı için takipte kal! 🎬 #Anime #MAE #Reels",
            },
        },
    }


def _validate_remote_package(result):
    if not isinstance(result, dict):
        raise RuntimeError("AI yanıtı beklenen biçimde değil.")
    scenes = result.get("scenes")
    social = result.get("social")
    if (
        not isinstance(scenes, list)
        or len(scenes) != 6
        or not isinstance(social, dict)
        or any(platform not in social for platform in ("youtube", "tiktok", "instagram"))
        or not isinstance(result.get("voiceover"), str)
    ):
        raise RuntimeError("AI yanıtı gerekli senaryo biçimini karşılamıyor.")
    return result


def _openai_json(prompt, config):
    api_key = config.get("OPENAI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("AI_PROVIDER=openai seçili ancak .env içinde OPENAI_API_KEY tanımlı değil.")
    model = config.get("OPENAI_MODEL", "gpt-4o-mini").strip() or "gpt-4o-mini"
    body = json.dumps({
        "model": model,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
    }).encode("utf-8")
    request = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=body,
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            response_data = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        raise RuntimeError(f"OpenAI isteği başarısız oldu (HTTP {error.code}).") from None
    except (urllib.error.URLError, TimeoutError):
        raise RuntimeError("OpenAI servisine bağlanılamadı.") from None
    try:
        return json.loads(response_data["choices"][0]["message"]["content"])
    except (KeyError, IndexError, TypeError, json.JSONDecodeError):
        raise RuntimeError("OpenAI geçerli JSON yanıtı vermedi.") from None


def generate_package(payload, config):
    data = validate_request(payload)
    provider = config.get("AI_PROVIDER", "template").strip().lower()
    if provider == "template":
        return _template_package(data)
    if provider != "openai":
        raise RuntimeError("AI_PROVIDER yalnızca 'template' veya 'openai' olabilir.")
    prompt = (
        "Aşağıdaki JSON brief'e göre 60 saniyelik, tam altı sahneli paket hazırla. "
        "Her sahne time, purpose, visual_prompt, animation_prompt, action, voiceover "
        "alanlarını içersin. Üst düzey alanlar title, logline, duration_seconds, "
        "continuity_note, scenes, voiceover ve youtube/tiktok/instagram anahtarları "
        "olan social olsun. Her platformda title ve description üret. "
        "Brief: " + json.dumps(data, ensure_ascii=False)
    )
    return _validate_remote_package(_openai_json(prompt, config))


def generate_ideas_for_provider(payload, config):
    provider = config.get("AI_PROVIDER", "template").strip().lower()
    if provider == "template":
        return generate_ideas(payload)
    if provider != "openai":
        raise RuntimeError("AI_PROVIDER yalnızca 'template' veya 'openai' olabilir.")
    data = validate_request(payload)
    prompt = (
        "Bu brief için birbirinden farklı tam üç Türkçe anime bölüm fikri üret. "
        "Yalnızca {\"ideas\":[{\"title\":\"...\",\"summary\":\"...\"}]} biçiminde JSON ver. "
        "MAE kanonuna sadık kal, verilmemiş ayrıntıları uydurma. Brief: "
        + json.dumps(data, ensure_ascii=False)
    )
    result = _openai_json(prompt, config)
    if not isinstance(result, dict) or not isinstance(result.get("ideas"), list) or len(result["ideas"]) != 3:
        raise RuntimeError("AI yanıtı üç fikir içermiyor.")
    if any(not isinstance(idea, dict) or not all(isinstance(idea.get(key), str) for key in ("title", "summary")) for idea in result["ideas"]):
        raise RuntimeError("AI fikir yanıtı gerekli alanları içermiyor.")
    result.setdefault("continuity_note", "Fikirleri yayın öncesi MAE hikâye kanonuna göre gözden geçirin.")
    return result

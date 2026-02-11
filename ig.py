import re
import json
import html
import requests
from http.cookiejar import MozillaCookieJar


COOKIE_FILE = "cookies.txt"


def fetch_instagram_data(url: str) -> dict:

    if not re.search(r'https?://(www\.)?instagram\.com/(p|reel|tv)/', url, re.I):
        return {"error": "invalid_or_missing_url"}

    headers = {
        "User-Agent": "Mozilla/5.0 (Linux; Android 11; Mobile)",
        "Accept": "text/html",
        "Accept-Language": "en-US,en;q=0.9"
    }

    session = requests.Session()
    session.cookies = MozillaCookieJar(COOKIE_FILE)

    try:
        session.cookies.load(ignore_discard=True, ignore_expires=True)
    except Exception:
        return {"error": "cookie_load_failed"}

    try:
        response = session.get(
            url,
            headers=headers,
            timeout=20,
            allow_redirects=True
        )
    except Exception:
        return {"error": "request_failed"}

    if response.status_code != 200:
        return {"error": f"request_failed_{response.status_code}"}

    html_text = response.text

    matches = re.findall(
        r'<script type="application/json"[^>]*data-sjs[^>]*>(.*?)</script>',
        html_text,
        re.S
    )

    raw_json = None
    for script_content in matches:
        if "xdt_api__v1__media__shortcode__web_info" in script_content:
            raw_json = html.unescape(script_content)
            break

    if not raw_json:
        return {"error": "media_data_not_found"}

    try:
        data = json.loads(raw_json)
        items = data["require"][0][3][0]["__bbox"]["require"][0][3][1]["__bbox"] \
            ["result"]["data"]["xdt_api__v1__media__shortcode__web_info"]["items"]
        item = items[0]
    except Exception:
        return {"error": "empty_media"}

    type_map = {1: "photo", 2: "video", 8: "carousel"}

    def pick_best(candidates):
        candidates.sort(key=lambda x: x.get("width", 0), reverse=True)
        return candidates[0].get("url")

    output = {
        "id": item.get("pk"),
        "shortcode": item.get("code"),
        "media_type": item.get("media_type"),
        "type": type_map.get(item.get("media_type"), "unknown"),
        "title": item.get("title"),
        "caption": item.get("caption", {}).get("text"),
        "likes": item.get("like_count"),
        "comment_count": item.get("comment_count"),
        "visibility": {
            "is_private": item.get("user", {}).get("is_private", False),
            "is_embeds_disabled": item.get("is_embeds_disabled", False),
            "is_unpublished": item.get("is_unpublished", False)
        },
        "profile": {
            "id": item.get("user", {}).get("pk"),
            "username": item.get("user", {}).get("username"),
            "full_name": item.get("user", {}).get("full_name"),
            "avatar_hd": item.get("user", {}).get("hd_profile_pic_url_info", {}).get("url"),
            "is_verified": item.get("user", {}).get("is_verified", False)
        },
        "photos_hd": [],
        "videos_hd": []
    }

    if item.get("image_versions2", {}).get("candidates"):
        best = pick_best(item["image_versions2"]["candidates"])
        if best:
            output["photos_hd"].append(best)

    if item.get("video_versions"):
        output["videos_hd"].append(item["video_versions"][0].get("url"))

    if item.get("carousel_media"):
        for media in item["carousel_media"]:
            if media.get("image_versions2", {}).get("candidates"):
                best = pick_best(media["image_versions2"]["candidates"])
                if best:
                    output["photos_hd"].append(best)

            if media.get("video_versions"):
                output["videos_hd"].append(media["video_versions"][0].get("url"))

    output["photos_hd"] = list(set(filter(None, output["photos_hd"])))
    output["videos_hd"] = list(set(filter(None, output["videos_hd"])))

    return output
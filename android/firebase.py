"""Firebase Android configuration and Gradle wiring for the generated Tauri app.

The Firebase config is deliberately kept out of Git. Local builds may place
android/google-services.json; CI may inject the same file from a GitHub secret.
"""
from __future__ import annotations

import json
import pathlib
import re


FIREBASE_DEPENDENCIES = (
    'implementation(platform("com.google.firebase:firebase-bom:35.2.0"))',
    'implementation("com.google.firebase:firebase-auth")',
    'implementation("com.google.firebase:firebase-analytics")',
    'implementation("com.google.firebase:firebase-firestore")',
    'implementation("com.google.firebase:firebase-storage")',
    'implementation("androidx.credentials:credentials:1.6.0")',
    'implementation("androidx.credentials:credentials-play-services-auth:1.6.0")',
    'implementation("com.google.android.libraries.identity.googleid:googleid:1.2.0")',
)


def _matching_brace(source: str, opening: int) -> int:
    depth = 0
    quote = None
    escaped = False
    line_comment = False
    block_comment = False
    index = opening
    while index < len(source):
        char = source[index]
        following = source[index + 1] if index + 1 < len(source) else ""
        if line_comment:
            if char == "\n":
                line_comment = False
        elif block_comment:
            if char == "*" and following == "/":
                block_comment = False
                index += 1
        elif quote:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == quote:
                quote = None
        elif char == "/" and following == "/":
            line_comment = True
            index += 1
        elif char == "/" and following == "*":
            block_comment = True
            index += 1
        elif char in ('"', "'"):
            quote = char
        elif char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                return index
        index += 1
    raise RuntimeError("Unbalanced braces in generated Android Gradle file")


def _locate_block(source: str, name: str) -> tuple[int, int, int]:
    matches = list(re.finditer(rf"(?m)^\s*{re.escape(name)}\s*\{{", source))
    if len(matches) != 1:
        raise RuntimeError(f"Expected exactly one {name} block; found {len(matches)}")
    opening = source.find("{", matches[0].start())
    return matches[0].start(), opening, _matching_brace(source, opening)


def _firebase_values(config_path: pathlib.Path) -> dict[str, str]:
    values = {
        "FIREBASE_PROJECT_ID": "",
        "FIREBASE_APP_ID": "",
        "FIREBASE_API_KEY": "",
        "FIREBASE_SENDER_ID": "",
        "FIREBASE_STORAGE_BUCKET": "",
        "FIREBASE_WEB_CLIENT_ID": "",
    }
    if not config_path.is_file():
        return values

    try:
        config = json.loads(config_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise RuntimeError(f"Firebase Android config is not valid JSON: {error}") from error

    project = config.get("project_info")
    if not isinstance(project, dict):
        raise RuntimeError("Firebase config is missing project_info")
    clients = config.get("client")
    if not isinstance(clients, list):
        raise RuntimeError("Firebase config is missing its Android client list")
    client = next((
        item for item in clients
        if isinstance(item, dict)
        and item.get("client_info", {}).get("android_client_info", {}).get("package_name") == "com.kira.app"
    ), None)
    if client is None:
        packages = sorted({
            item.get("client_info", {}).get("android_client_info", {}).get("package_name", "")
            for item in clients if isinstance(item, dict)
        })
        raise RuntimeError(
            "Firebase config must register the current Avan package com.kira.app; "
            f"found: {', '.join(packages) or 'none'}"
        )

    client_info = client.get("client_info", {})
    app_id = client_info.get("mobilesdk_app_id", "")
    api_keys = client.get("api_key", [])
    api_key = api_keys[0].get("current_key", "") if api_keys and isinstance(api_keys[0], dict) else ""
    oauth_clients = client.get("oauth_client", [])
    web_client = next((
        item.get("client_id", "") for item in oauth_clients
        if isinstance(item, dict) and str(item.get("client_type")) == "3"
    ), "")
    project_id = project.get("project_id", "")
    sender_id = project.get("project_number", "")
    storage_bucket = project.get("storage_bucket", "")

    if not all((project_id, app_id, api_key, sender_id)):
        raise RuntimeError("Firebase config is missing project ID, Android app ID, API key, or sender ID")
    values.update({
        "FIREBASE_PROJECT_ID": str(project_id),
        "FIREBASE_APP_ID": str(app_id),
        "FIREBASE_API_KEY": str(api_key),
        "FIREBASE_SENDER_ID": str(sender_id),
        "FIREBASE_STORAGE_BUCKET": str(storage_bucket or ""),
        "FIREBASE_WEB_CLIENT_ID": str(web_client or ""),
    })
    return values


def _set_build_config_field(source: str, field: str, value: str) -> str:
    declaration = f'buildConfigField("String", "{field}", {json.dumps(json.dumps(value))})'
    _, opening, closing = _locate_block(source, "defaultConfig")
    body = source[opening + 1:closing]
    pattern = re.compile(rf'(?m)^[ \t]*buildConfigField\("String",[ \t]*"{re.escape(field)}",.*\)[ \t]*
    if pattern.search(body):
        body = pattern.sub("        " + declaration, body)
    else:
        body = body.rstrip() + "\n        " + declaration + "\n    "
    return source[:opening + 1] + body + source[closing:]


def configure_firebase(app_dir: pathlib.Path, config_path: pathlib.Path) -> dict[str, str]:
    """Add Firebase/Google Credential Manager dependencies and safe BuildConfig values."""
    gradle_path = app_dir / "build.gradle.kts"
    if not gradle_path.is_file():
        raise RuntimeError(f"Generated Android app Gradle file is missing: {gradle_path}")
    values = _firebase_values(config_path)
    source = gradle_path.read_text(encoding="utf-8")

    _, dependencies_open, dependencies_close = _locate_block(source, "dependencies")
    body = source[dependencies_open + 1:dependencies_close]
    for dependency in FIREBASE_DEPENDENCIES:
        if dependency not in body:
            body = body.rstrip() + "\n    " + dependency + "\n"
    source = source[:dependencies_open + 1] + body + source[dependencies_close:]

    _, android_open, android_close = _locate_block(source, "android")
    android_body = source[android_open + 1:android_close]
    build_features = list(re.finditer(r"(?m)^\s*buildFeatures\s*\{", android_body))
    if build_features:
        feature_open = android_body.find("{", build_features[0].start())
        feature_close = _matching_brace(android_body, feature_open)
        feature_body = android_body[feature_open + 1:feature_close]
        if not re.search(r"(?m)^\s*buildConfig\s*=\s*true\s*$", feature_body):
            feature_body = feature_body.rstrip() + "\n        buildConfig = true\n    "
        android_body = android_body[:feature_open + 1] + feature_body + android_body[feature_close:]
    else:
        android_body = android_body.rstrip() + "\n    buildFeatures { buildConfig = true }\n"
    source = source[:android_open + 1] + android_body + source[android_close:]

    for field, value in values.items():
        source = _set_build_config_field(source, field, value)

    gradle_path.write_text(source, encoding="utf-8")
    return values
)
    if pattern.search(body):
        body = pattern.sub("        " + declaration, body)
    else:
        body = body.rstrip() + "\n        " + declaration + "\n    "
    return source[:opening + 1] + body + source[closing:]


def configure_firebase(app_dir: pathlib.Path, config_path: pathlib.Path) -> dict[str, str]:
    """Add Firebase/Google Credential Manager dependencies and safe BuildConfig values."""
    gradle_path = app_dir / "build.gradle.kts"
    if not gradle_path.is_file():
        raise RuntimeError(f"Generated Android app Gradle file is missing: {gradle_path}")
    values = _firebase_values(config_path)
    source = gradle_path.read_text(encoding="utf-8")

    _, dependencies_open, dependencies_close = _locate_block(source, "dependencies")
    body = source[dependencies_open + 1:dependencies_close]
    for dependency in FIREBASE_DEPENDENCIES:
        if dependency not in body:
            body = body.rstrip() + "\n    " + dependency + "\n"
    source = source[:dependencies_open + 1] + body + source[dependencies_close:]

    _, android_open, android_close = _locate_block(source, "android")
    android_body = source[android_open + 1:android_close]
    build_features = list(re.finditer(r"(?m)^\s*buildFeatures\s*\{", android_body))
    if build_features:
        feature_open = android_body.find("{", build_features[0].start())
        feature_close = _matching_brace(android_body, feature_open)
        feature_body = android_body[feature_open + 1:feature_close]
        if not re.search(r"(?m)^\s*buildConfig\s*=\s*true\s*$", feature_body):
            feature_body = feature_body.rstrip() + "\n        buildConfig = true\n    "
        android_body = android_body[:feature_open + 1] + feature_body + android_body[feature_close:]
    else:
        android_body = android_body.rstrip() + "\n    buildFeatures { buildConfig = true }\n"
    source = source[:android_open + 1] + android_body + source[android_close:]

    for field, value in values.items():
        source = _set_build_config_field(source, field, value)

    gradle_path.write_text(source, encoding="utf-8")
    return values

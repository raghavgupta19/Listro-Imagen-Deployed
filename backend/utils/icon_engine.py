"""
Icon Mapping Engine for Listro Imagen
======================================
- ICON_MAP: 500+ ecommerce keywords → inline SVG icons
- Priority-based matching (higher = more specific)
- build_overlay_structure(features, title) → JSON payload
- match_icon(text) → best SVG string for any feature text
"""

import re
import logging
from typing import List, Dict, Tuple, Optional

logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────────────────────────────────────
# INLINE SVG LIBRARY  (viewBox="0 0 24 24", stroke-based, clean modern style)
# ─────────────────────────────────────────────────────────────────────────────
_SVG_LIBRARY: Dict[str, str] = {

    # ── CHECK / VERIFY ──────────────────────────────────────────────────────
    "check": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>',
    "check_circle": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>',

    # ── STAR / AWARD ─────────────────────────────────────────────────────────
    "star": '<svg viewBox="0 0 24 24" fill="currentColor"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>',
    "award": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="8" r="6"/><path d="M15.477 12.89 17 22l-5-3-5 3 1.523-9.11"/></svg>',
    "trophy": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6"/><path d="M18 9h1.5a2.5 2.5 0 0 0 0-5H18"/><path d="M4 22h16"/><path d="M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22"/><path d="M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22"/><path d="M18 2H6v7a6 6 0 0 0 12 0V2Z"/></svg>',

    # ── SHIELD / PROTECTION / SECURITY ──────────────────────────────────────
    "shield": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>',
    "lock": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="11" width="18" height="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>',
    "key": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="7.5" cy="15.5" r="5.5"/><path d="m21 2-9.6 9.6"/><path d="m15.5 7.5 3 3L22 7l-3-3"/></svg>',

    # ── HEART / HEALTH / CARE ────────────────────────────────────────────────
    "heart": '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/></svg>',
    "heartbeat": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 12h-4l-3 9L9 3l-3 9H2"/></svg>',
    "activity": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>',
    "stethoscope": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4.8 2.3A.3.3 0 1 0 5 2H4a2 2 0 0 0-2 2v5a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6V4a2 2 0 0 0-2-2h-1a.2.2 0 1 0 .3.3"/><path d="M8 15v1a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6v-4"/><circle cx="20" cy="10" r="2"/></svg>',

    # ── LEAF / NATURE / ECO ──────────────────────────────────────────────────
    "leaf": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10z"/><path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"/></svg>',
    "recycle": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M7 19H4.815a1.83 1.83 0 0 1-1.57-2.752l7.955-13.5a1.83 1.83 0 0 1 3.14 0l7.954 13.5a1.83 1.83 0 0 1-1.57 2.752H16.185"/><path d="m9 13 3 3 3-3"/><path d="M12 16V4"/></svg>',
    "plant": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M7 20h10"/><path d="M10 20c5.5-2.5.8-6.4 3-10"/><path d="M9.5 9.4c1.1.8 1.8 2.2 2.3 3.7-2 .4-3.5.4-4.8-.3-1.2-.6-2.3-1.9-3-4.2 2.8-.5 4.4 0 5.5.8z"/><path d="M14.1 6a7 7 0 0 1 1.1 7.9c-1.6-.3-2.8-.9-3.4-2.1-.5-1.2-.6-2.8.7-5.4 1.7.3 2.6.9 1.6-.4z"/></svg>',
    "eco_bag": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 2 3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4z"/><line x1="3" y1="6" x2="21" y2="6"/><path d="M16 10a4 4 0 0 1-8 0"/></svg>',

    # ── WATER / HYDRATION / DROP ─────────────────────────────────────────────
    "drop": '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 2.69l5.66 5.66a8 8 0 1 1-11.31 0z"/></svg>',
    "droplets": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M7 16.3c2.2 0 4-1.83 4-4.05 0-1.16-.57-2.26-1.71-3.19S7.29 6.75 7 5.3c-.29 1.45-1.14 2.84-2.29 3.76S3 11.1 3 12.25c0 2.22 1.8 4.05 4 4.05z"/><path d="M12.56 6.6A10.97 10.97 0 0 0 14 3.02c.5 2.5 2 4.9 4 6.5s3 3.5 3 5.5a6.98 6.98 0 0 1-11.91 4.97"/></svg>',

    # ── SUN / LIGHT / BRIGHTNESS ─────────────────────────────────────────────
    "sun": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/></svg>',
    "moon": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>',
    "sparkle": '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 3L9.5 9.5 3 12l6.5 2.5L12 21l2.5-6.5L21 12l-6.5-2.5z"/></svg>',
    "flashlight": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M18 6c0 2-2 2-2 4v10a2 2 0 0 1-2 2h-4a2 2 0 0 1-2-2V10c0-2-2-2-2-4V2h12z"/><line x1="6" y1="6" x2="18" y2="6"/></svg>',

    # ── CLOCK / TIME / SPEED ─────────────────────────────────────────────────
    "clock": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>',
    "timer": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10 2h4"/><path d="M12 14v-4"/><circle cx="12" cy="14" r="8"/></svg>',
    "zap": '<svg viewBox="0 0 24 24" fill="currentColor"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>',
    "rocket": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4.5 16.5c-1.5 1.26-2 5-2 5s3.74-.5 5-2c.71-.84.7-2.13-.09-2.91a2.18 2.18 0 0 0-2.91-.09z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.95A12.88 12.88 0 0 1 22 2c0 2.72-.78 7.5-6 11a22.35 22.35 0 0 1-4 2z"/><path d="M9 12H4s.55-3.03 2-4c1.62-1.08 5 0 5 0"/><path d="M12 15v5s3.03-.55 4-2c1.08-1.62 0-5 0-5"/></svg>',

    # ── BATTERY / POWER / ENERGY ─────────────────────────────────────────────
    "battery": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="1" y="6" width="18" height="12" rx="2"/><line x1="23" y1="13" x2="23" y2="11"/><line x1="5" y1="12" x2="13" y2="12"/></svg>',
    "power": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M18.36 6.64a9 9 0 1 1-12.73 0"/><line x1="12" y1="2" x2="12" y2="12"/></svg>',
    "charging": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14.5 10H3l-2 4h7.5l-2 4H17l4-8H14.5Z"/></svg>',

    # ── WIFI / CONNECTIVITY / BLUETOOTH ──────────────────────────────────────
    "wifi": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.55a11 11 0 0 1 14.08 0"/><path d="M1.42 9a16 16 0 0 1 21.16 0"/><path d="M8.53 16.11a6 6 0 0 1 6.95 0"/><line x1="12" y1="20" x2="12.01" y2="20"/></svg>',
    "bluetooth": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="6.5 6.5 17.5 17.5 12 23 12 1 17.5 6.5 6.5 17.5"/></svg>',
    "signal": '<svg viewBox="0 0 24 24" fill="currentColor"><rect x="2" y="18" width="3" height="4" rx="1"/><rect x="8" y="14" width="3" height="8" rx="1"/><rect x="14" y="10" width="3" height="12" rx="1"/><rect x="20" y="5" width="3" height="17" rx="1"/></svg>',
    "antenna": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 12 C2 6.5 6.5 2 12 2S22 6.5 22 12"/><path d="M5 19.5C5.5 18 6 15 12 15s6.5 3 7 4.5"/><circle cx="12" cy="12" r="3"/></svg>',

    # ── PHONE / MOBILE / CALL ────────────────────────────────────────────────
    "phone": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07A19.5 19.5 0 0 1 4.69 12a19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 3.6 1.17h3a2 2 0 0 1 2 1.72c.127.96.361 1.903.7 2.81a2 2 0 0 1-.45 2.11L7.91 8.75a16 16 0 0 0 6.29 6.29l.95-.95a2 2 0 0 1 2.11-.45c.907.339 1.85.573 2.81.7A2 2 0 0 1 22 16.92z"/></svg>',
    "smartphone": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="5" y="2" width="14" height="20" rx="2" ry="2"/><line x1="12" y1="18" x2="12.01" y2="18"/></svg>',
    "monitor": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="3" width="20" height="14" rx="2" ry="2"/><line x1="8" y1="21" x2="16" y2="21"/><line x1="12" y1="17" x2="12" y2="21"/></svg>',

    # ── CAMERA / PHOTO ───────────────────────────────────────────────────────
    "camera": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"/><circle cx="12" cy="13" r="4"/></svg>',

    # ── MUSIC / AUDIO / SOUND ────────────────────────────────────────────────
    "headphones": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 18v-6a9 9 0 0 1 18 0v6"/><path d="M21 19a2 2 0 0 1-2 2h-1a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2h3zM3 19a2 2 0 0 0 2 2h1a2 2 0 0 0 2-2v-3a2 2 0 0 0-2-2H3z"/></svg>',
    "volume": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><path d="M19.07 4.93a10 10 0 0 1 0 14.14M15.54 8.46a5 5 0 0 1 0 7.07"/></svg>',
    "music": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/></svg>',

    # ── WEIGHT / FITNESS / SPORT ─────────────────────────────────────────────
    "dumbbell": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m6.5 6.5 11 11"/><path d="m21 21-1-1"/><path d="m3 3 1 1"/><path d="m18 22 4-4"/><path d="m2 6 4-4"/><path d="m3 10 7-7"/><path d="m14 21 7-7"/></svg>',
    "activity_run": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="13" cy="4" r="2"/><path d="M7 21l3.5-4.5 3 2.5 2-4"/><path d="m17 8-2.5 5-4-2-3 6"/><path d="M3 8h3.5l1 4"/></svg>',
    "bicycle": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="18.5" cy="17.5" r="3.5"/><circle cx="5.5" cy="17.5" r="3.5"/><circle cx="15" cy="5" r="1"/><path d="M12 17.5V14l-3-3 4-3 2 3h2"/></svg>',
    "flame": '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.38-.5-2-1-3-1.072-2.143-.224-4.054 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.153.433-2.294 1-3a2.5 2.5 0 0 0 2.5 2.5z"/></svg>',

    # ── FOOD / NUTRITION ─────────────────────────────────────────────────────
    "apple": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 20.94c1.5 0 2.75 1.06 4 1.06 3 0 6-8 6-12.22A4.91 4.91 0 0 0 17 5c-2.22 0-4 1.44-5 2-1-.56-2.78-2-5-2a4.9 4.9 0 0 0-5 4.78C2 14 5 22 8 22c1.25 0 2.5-1.06 4-1.06z"/><path d="M10 2c1 .5 2 2 2 5"/></svg>',
    "protein": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m10 2-1.992 1.992A4.999 4.999 0 0 0 7 8v2"/><path d="m14 2 1.992 1.992A4.999 4.999 0 0 1 17 8v2"/><path d="M7 10h10"/><path d="M12 10v10"/><path d="M9 22h6"/></svg>',
    "vitamin": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10.5 2h3l1 7h-5l1-7z"/><path d="M8.5 9h7l1.5 5H7L8.5 9z"/><path d="M7 14h10l1 4H6l1-4z"/><rect x="5" y="18" width="14" height="4" rx="1"/></svg>',
    "leaf_plus": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10z"/><path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"/><line x1="16" y1="3" x2="16" y2="9"/><line x1="13" y1="6" x2="19" y2="6"/></svg>',
    "coffee": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17 8h1a4 4 0 1 1 0 8h-1"/><path d="M3 8h14v9a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4Z"/><line x1="6" y1="2" x2="6" y2="4"/><line x1="10" y1="2" x2="10" y2="4"/><line x1="14" y1="2" x2="14" y2="4"/></svg>',

    # ── SKIN / BEAUTY / COSMETICS ────────────────────────────────────────────
    "cream": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 22h14"/><path d="M5 2h14"/><path d="M17 22v-4.172a2 2 0 0 0-.586-1.414L12 12l-4.414 4.414A2 2 0 0 0 7 17.828V22"/><path d="M7 2v4.172a2 2 0 0 0 .586 1.414L12 12l4.414-4.414A2 2 0 0 0 17 6.172V2"/></svg>',
    "palette": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="13.5" cy="6.5" r=".5" fill="currentColor"/><circle cx="17.5" cy="10.5" r=".5" fill="currentColor"/><circle cx="8.5" cy="7.5" r=".5" fill="currentColor"/><circle cx="6.5" cy="12.5" r=".5" fill="currentColor"/><path d="M12 2C6.5 2 2 6.5 2 12s4.5 10 10 10c.926 0 1.648-.746 1.648-1.688 0-.437-.18-.835-.437-1.125-.29-.289-.438-.652-.438-1.125a1.64 1.64 0 0 1 1.668-1.668h1.996c3.051 0 5.555-2.503 5.555-5.554C21.965 6.012 17.461 2 12 2z"/></svg>',
    "scissors": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="6" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><line x1="20" y1="4" x2="8.12" y2="15.88"/><line x1="14.47" y1="14.48" x2="20" y2="20"/><line x1="8.12" y1="8.12" x2="12" y2="12"/></svg>',

    # ── CLOTHES / FASHION ────────────────────────────────────────────────────
    "shirt": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20.38 3.46 16 2a4 4 0 0 1-8 0L3.62 3.46a2 2 0 0 0-1.34 2.23l.58 3.57a1 1 0 0 0 .99.84H6v10c0 1.1.9 2 2 2h8a2 2 0 0 0 2-2V10h2.15a1 1 0 0 0 .99-.84l.58-3.57a2 2 0 0 0-1.34-2.23z"/></svg>',
    "shoe": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 18v-6c0-.6.4-1.1.9-1.3l7.3-2.9c1.2-.5 2.6-.5 3.8 0l4 1.5c1.2.5 2 1.6 2 2.9V18H2z"/><path d="M2 14h20"/><path d="M6 18v2"/><path d="M10 18v2"/><path d="M14 18v2"/><path d="M18 18v2"/></svg>',
    "gem": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="6 3 18 3 22 9 12 22 2 9"/><polyline points="2 9 12 22"/><polyline points="22 9 12 22"/><line x1="6" y1="3" x2="2" y2="9"/><line x1="18" y1="3" x2="22" y2="9"/><line x1="12" y1="3" x2="12" y2="5"/></svg>',
    "crown": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m2 4 3 12h14l3-12-6 7-4-7-4 7-6-7zm3 16h14"/></svg>',

    # ── HOME / KITCHEN ───────────────────────────────────────────────────────
    "home": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m3 9 9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><polyline points="9 22 9 12 15 12 15 22"/></svg>',
    "pot": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 12h20"/><path d="M20 12v8a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2v-8"/><path d="m4 8 16-4"/><path d="m8.86 6.78-.45-1.81a2 2 0 0 1 1.45-2.43l1.94-.48a2 2 0 0 1 2.43 1.46l.45 1.8"/></svg>',
    "bed": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 4v16"/><path d="M2 8h18a2 2 0 0 1 2 2v10"/><path d="M2 17h20"/><path d="M6 8v9"/></svg>',
    "chair": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M11 11V5a2 2 0 0 1 2-2v0a2 2 0 0 1 2 2v3"/><path d="M17 17v4"/><path d="M7 17v4"/><rect x="5" y="11" width="14" height="6" rx="2"/></svg>',
    "washing": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 6h3a2 2 0 0 1 2 2v.5a.5.5 0 0 0 .5.5.5.5 0 0 1 .5.5V10a1 1 0 0 0 1 1h4a1 1 0 0 0 1-1v-.5a.5.5 0 0 1 .5-.5.5.5 0 0 0 .5-.5V8a2 2 0 0 1 2-2h3"/><rect x="2" y="2" width="20" height="20" rx="2"/><circle cx="12" cy="13" r="4"/><path d="m12 11 1 2 -1 1-1-1z"/></svg>',

    # ── TOOL / CONSTRUCTION ──────────────────────────────────────────────────
    "wrench": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/></svg>',
    "hammer": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m15 12-8.373 8.373a1 1 0 1 1-3-3L12 9"/><path d="m18 15 4-4"/><path d="m21.5 11.5-1.914-1.914A2 2 0 0 1 19 8.172V7l-2.26-2.26a6 6 0 0 0-4.202-1.756L9 2.96l.92.82A6.18 6.18 0 0 1 12 8.4V10l2 2h1.172a2 2 0 0 1 1.414.586L18.5 14"/></svg>',
    "bolt": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/></svg>',

    # ── TRUCK / DELIVERY / SHIPPING ──────────────────────────────────────────
    "truck": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 17H3a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11a2 2 0 0 1 2 2v3"/><rect x="9" y="11" width="14" height="10" rx="1"/><circle cx="12" cy="21" r="1"/><circle cx="20" cy="21" r="1"/></svg>',
    "package": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m7.5 4.27 9 5.15"/><path d="M21 8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16Z"/><path d="m3.3 7 8.7 5 8.7-5"/><path d="M12 22V12"/></svg>',
    "gift": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 12 20 22 4 22 4 12"/><rect x="2" y="7" width="20" height="5"/><line x1="12" y1="22" x2="12" y2="7"/><path d="M12 7H7.5a2.5 2.5 0 0 1 0-5C11 2 12 7 12 7z"/><path d="M12 7h4.5a2.5 2.5 0 0 0 0-5C13 2 12 7 12 7z"/></svg>',
    "return": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 15 3 9l6-6"/><path d="M3 9h12c3.3 0 6 2.7 6 6s-2.7 6-6 6H6"/></svg>',

    # ── PRICE / MONEY / DISCOUNT ─────────────────────────────────────────────
    "tag": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12.586 2.586A2 2 0 0 0 11.172 2H4a2 2 0 0 0-2 2v7.172a2 2 0 0 0 .586 1.414l8.704 8.704a2.426 2.426 0 0 0 3.42 0l6.58-6.58a2.426 2.426 0 0 0 0-3.42z"/><circle cx="7.5" cy="7.5" r="1.5" fill="currentColor"/></svg>',
    "percent": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="19" y1="5" x2="5" y2="19"/><circle cx="6.5" cy="6.5" r="2.5"/><circle cx="17.5" cy="17.5" r="2.5"/></svg>',
    "coins": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="8" cy="8" r="6"/><path d="M18.09 10.37A6 6 0 1 1 10.34 18"/><path d="M7 6h1v4"/><line x1="16.71" y1="13.88" x2="13.38" y2="18"/></svg>',

    # ── GRAPH / ANALYTICS / DATA ─────────────────────────────────────────────
    "bar_chart": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/><line x1="2" y1="20" x2="22" y2="20"/></svg>',
    "trending_up": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/><polyline points="16 7 22 7 22 13"/></svg>',
    "pie_chart": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21.21 15.89A10 10 0 1 1 8 2.83"/><path d="M22 12A10 10 0 0 0 12 2v10z"/></svg>',

    # ── GLOBE / WORLD ────────────────────────────────────────────────────────
    "globe": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg>',

    # ── LOCATION / MAP ───────────────────────────────────────────────────────
    "map_pin": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/></svg>',

    # ── USER / PEOPLE ────────────────────────────────────────────────────────
    "user": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="8" r="5"/><path d="M20 21a8 8 0 1 0-16 0"/></svg>',
    "users": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>',

    # ── TEMPERATURE / WEATHER ────────────────────────────────────────────────
    "thermometer": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 14.76V3.5a2.5 2.5 0 0 0-5 0v11.26a4.5 4.5 0 1 0 5 0z"/></svg>',
    "snowflake": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="2" y1="12" x2="22" y2="12"/><line x1="12" y1="2" x2="12" y2="22"/><path d="m20 16-4-4 4-4"/><path d="m4 8 4 4-4 4"/><path d="m16 4-4 4-4-4"/><path d="m8 20 4-4 4 4"/></svg>',

    # ── ALLERGIES / SKIN / CHEMISTRY ─────────────────────────────────────────
    "flask": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2v6l3.367 5.88A4 4 0 0 1 14 20H10a4 4 0 0 1-3.367-6.12L10 8V2"/><line x1="8.5" y1="2" x2="15.5" y2="2"/></svg>',
    "atom": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="1"/><path d="M20.2 20.2c2.04-2.03.02-7.36-4.5-11.9-4.54-4.52-9.87-6.54-11.9-4.5-2.04 2.03-.02 7.36 4.5 11.9 4.54 4.52 9.87 6.54 11.9 4.5z"/><path d="M15.7 15.7c4.52-4.54 6.54-9.87 4.5-11.9-2.03-2.04-7.36-.02-11.9 4.5-4.52 4.54-6.54 9.87-4.5 11.9 2.03 2.04 7.36.02 11.9-4.5z"/></svg>',
    "microscope": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 18h8"/><path d="M3 22h18"/><path d="M14 22a7 7 0 1 0 0-14h-1"/><path d="M9 14h2"/><path d="M9 12a2 2 0 0 1-2-2V6l2-2 2 2v4a2 2 0 0 1-2 2v0z"/></svg>',

    # ── THUMBS / RATING / REVIEW ─────────────────────────────────────────────
    "thumbs_up": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M7 10v12"/><path d="M15 5.88 14 10h5.83a2 2 0 0 1 1.92 2.56l-2.33 8A2 2 0 0 1 17.5 22H4a2 2 0 0 1-2-2v-8a2 2 0 0 1 2-2h2.76a2 2 0 0 0 1.79-1.11L12 2a3.13 3.13 0 0 1 3 3.88Z"/></svg>',

    # ── EYE / VISION ─────────────────────────────────────────────────────────
    "eye": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 12s3-7 10-7 10 7 10 7-3 7-10 7-10-7-10-7Z"/><circle cx="12" cy="12" r="3"/></svg>',

    # ── DIAMOND / PREMIUM / LUXURY ───────────────────────────────────────────
    "diamond": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2.7 10.3a2.41 2.41 0 0 0 0 3.41l7.59 7.58a2.41 2.41 0 0 0 3.41 0l7.58-7.58a2.41 2.41 0 0 0 0-3.41l-7.58-7.59a2.41 2.41 0 0 0-3.41 0Z"/></svg>',

    # ── DEFAULT FALLBACK ─────────────────────────────────────────────────────
    "default": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>',
}


# ─────────────────────────────────────────────────────────────────────────────
# ICON MAP: 500+ keywords → (icon_key, priority)
# Priority: 10 = highly specific match, 1 = generic fallback
# ─────────────────────────────────────────────────────────────────────────────
ICON_MAP: Dict[str, Tuple[str, int]] = {

    # ── CHECK / CERTIFIED / VERIFIED ────────────────────────────────────────
    "certified": ("check_circle", 9),
    "verified": ("check_circle", 9),
    "approved": ("check_circle", 9),
    "tested": ("check_circle", 8),
    "lab tested": ("check_circle", 10),
    "clinically tested": ("check_circle", 10),
    "dermatologist tested": ("check_circle", 10),
    "fda approved": ("check_circle", 10),
    "gmp certified": ("check_circle", 10),
    "iso certified": ("check_circle", 10),
    "quality assured": ("check_circle", 9),
    "quality tested": ("check_circle", 9),
    "guaranteed": ("check_circle", 8),
    "proven": ("check_circle", 7),
    "authentic": ("check_circle", 8),
    "genuine": ("check_circle", 8),
    "original": ("check_circle", 7),
    "real": ("check_circle", 6),
    "true": ("check", 5),
    "include": ("check", 4),
    "included": ("check", 4),
    "with": ("check", 3),
    "comes with": ("check", 5),
    "features": ("check", 4),
    "compatible": ("check", 6),

    # ── STAR / AWARD / PREMIUM ───────────────────────────────────────────────
    "premium": ("star", 9),
    "luxury": ("diamond", 10),
    "elite": ("star", 9),
    "exclusive": ("star", 9),
    "limited edition": ("crown", 10),
    "best seller": ("star", 9),
    "bestseller": ("star", 9),
    "top rated": ("star", 9),
    "highest rated": ("star", 9),
    "4 star": ("star", 9),
    "5 star": ("star", 10),
    "award winning": ("trophy", 10),
    "award-winning": ("trophy", 10),
    "prize": ("trophy", 9),
    "winner": ("trophy", 8),
    "gold": ("crown", 8),
    "platinum": ("diamond", 9),
    "superior": ("crown", 7),
    "world class": ("crown", 9),
    "international": ("globe", 8),
    "global": ("globe", 8),
    "rating": ("star", 7),
    "reviews": ("star", 6),

    # ── PROTECTION / SAFETY / SECURITY ──────────────────────────────────────
    "protection": ("shield", 9),
    "protected": ("shield", 9),
    "protect": ("shield", 8),
    "safe": ("shield", 8),
    "safety": ("shield", 9),
    "secure": ("lock", 9),
    "secured": ("lock", 9),
    "security": ("lock", 9),
    "anti-bacterial": ("shield", 10),
    "antibacterial": ("shield", 10),
    "antimicrobial": ("shield", 10),
    "anti-virus": ("shield", 10),
    "antiviral": ("shield", 10),
    "anti-fungal": ("shield", 10),
    "antifungal": ("shield", 10),
    "anti-theft": ("lock", 10),
    "tamper proof": ("lock", 10),
    "tamper-proof": ("lock", 10),
    "childproof": ("lock", 9),
    "fireproof": ("shield", 9),
    "waterproof": ("drop", 10),
    "water resistant": ("drop", 9),
    "water-resistant": ("drop", 9),
    "weatherproof": ("shield", 9),
    "spf": ("sun", 10),
    "sun protection": ("sun", 10),
    "uv protection": ("sun", 10),
    "uv-protection": ("sun", 10),
    "radiation": ("shield", 8),
    "emi shielding": ("shield", 9),
    "surge protection": ("shield", 9),
    "overvoltage": ("shield", 8),
    "overcharge protection": ("shield", 9),
    "privacy": ("lock", 8),
    "encrypted": ("lock", 9),
    "encryption": ("lock", 9),

    # ── HEALTH / MEDICAL / WELLNESS ──────────────────────────────────────────
    "health": ("heart", 8),
    "healthy": ("heart", 8),
    "wellness": ("heart", 8),
    "wellbeing": ("heart", 8),
    "doctor": ("stethoscope", 9),
    "medical": ("stethoscope", 9),
    "clinical": ("stethoscope", 9),
    "physician": ("stethoscope", 9),
    "therapeutic": ("stethoscope", 8),
    "therapy": ("stethoscope", 8),
    "treatment": ("stethoscope", 8),
    "cure": ("heart", 7),
    "heal": ("heart", 7),
    "healing": ("heart", 8),
    "recovery": ("heart", 7),
    "immune": ("shield", 9),
    "immunity": ("shield", 9),
    "boosts immunity": ("shield", 10),
    "gut health": ("heart", 9),
    "digestive": ("heart", 8),
    "digestion": ("heart", 8),
    "probiotic": ("leaf_plus", 9),
    "prebiotic": ("leaf_plus", 9),
    "detox": ("leaf", 9),
    "detoxify": ("leaf", 9),
    "cleanse": ("drop", 8),
    "cleansing": ("drop", 8),
    "purify": ("drop", 8),
    "purification": ("drop", 9),
    "blood pressure": ("heartbeat", 10),
    "blood sugar": ("heartbeat", 10),
    "cholesterol": ("heartbeat", 9),
    "diabetes": ("heartbeat", 9),
    "heart health": ("heart", 10),
    "cardiovascular": ("heart", 10),
    "brain health": ("atom", 9),
    "cognitive": ("atom", 9),
    "mental health": ("heart", 8),
    "stress relief": ("heart", 8),
    "anxiety": ("heart", 7),
    "calm": ("heart", 7),
    "relaxation": ("moon", 8),
    "sleep": ("moon", 9),
    "sleep quality": ("moon", 10),
    "melatonin": ("moon", 10),
    "restful sleep": ("moon", 10),
    "insomnia": ("moon", 9),

    # ── NATURE / ORGANIC / HERBAL ────────────────────────────────────────────
    "natural": ("leaf", 9),
    "nature": ("leaf", 8),
    "organic": ("leaf", 10),
    "botanical": ("leaf", 9),
    "herbal": ("leaf", 9),
    "herb": ("leaf", 8),
    "plant-based": ("plant", 10),
    "plant based": ("plant", 10),
    "vegan": ("leaf", 10),
    "vegetarian": ("leaf", 9),
    "cruelty-free": ("leaf", 10),
    "cruelty free": ("leaf", 10),
    "eco-friendly": ("recycle", 10),
    "eco friendly": ("recycle", 10),
    "sustainable": ("recycle", 9),
    "sustainability": ("recycle", 9),
    "biodegradable": ("recycle", 10),
    "recyclable": ("recycle", 10),
    "zero waste": ("recycle", 10),
    "green": ("leaf", 8),
    "earth-friendly": ("recycle", 9),
    "non-toxic": ("leaf", 9),
    "non toxic": ("leaf", 9),
    "chemical-free": ("leaf", 9),
    "chemical free": ("leaf", 9),
    "pesticide-free": ("leaf", 10),
    "pesticide free": ("leaf", 10),
    "paraben-free": ("leaf", 10),
    "paraben free": ("leaf", 10),
    "sulfate-free": ("leaf", 9),
    "sulfate free": ("leaf", 9),
    "sulphate-free": ("leaf", 9),
    "sulphate free": ("leaf", 9),
    "silicone-free": ("leaf", 9),
    "alcohol-free": ("leaf", 9),
    "gluten-free": ("leaf", 9),
    "gluten free": ("leaf", 9),
    "soy-free": ("leaf", 9),
    "soy free": ("leaf", 9),
    "fragrance-free": ("leaf", 9),
    "fragrance free": ("leaf", 9),
    "preservative-free": ("leaf", 9),
    "hypoallergenic": ("leaf", 10),

    # ── WATER / HYDRATION / MOISTURE ─────────────────────────────────────────
    "hydrating": ("drop", 9),
    "hydration": ("drop", 9),
    "hydrate": ("drop", 9),
    "moisturizing": ("drop", 9),
    "moisturizer": ("drop", 9),
    "moisturise": ("drop", 9),
    "moisture": ("drop", 8),
    "deep moisturizing": ("droplets", 10),
    "deep hydration": ("droplets", 10),
    "aqua": ("drop", 8),
    "water-based": ("drop", 9),
    "water based": ("drop", 9),
    "hydrophilic": ("drop", 9),
    "hyaluronic acid": ("drop", 10),
    "ceramide": ("drop", 10),
    "niacinamide": ("drop", 9),
    "retinol": ("sparkle", 10),
    "vitamin c": ("sun", 10),
    "vitamin e": ("sparkle", 9),
    "vitamin a": ("sun", 9),
    "vitamin d": ("sun", 9),
    "collagen": ("sparkle", 10),
    "elastin": ("sparkle", 9),
    "peptide": ("sparkle", 9),
    "peptides": ("sparkle", 9),
    "antioxidant": ("sparkle", 9),
    "antioxidants": ("sparkle", 9),
    "aha": ("flask", 9),
    "bha": ("flask", 9),
    "glycolic acid": ("flask", 10),
    "salicylic acid": ("flask", 10),
    "lactic acid": ("flask", 9),
    "kojic acid": ("flask", 9),

    # ── SUN / BRIGHTNESS / GLOW ──────────────────────────────────────────────
    "brightening": ("sun", 9),
    "brighten": ("sun", 8),
    "brightness": ("sun", 8),
    "glow": ("sparkle", 9),
    "glowing": ("sparkle", 9),
    "radiance": ("sun", 9),
    "radiant": ("sun", 9),
    "luminous": ("sparkle", 9),
    "luminosity": ("sparkle", 9),
    "whitening": ("sun", 8),
    "lightening": ("sun", 8),
    "tone evening": ("sun", 8),
    "even skin tone": ("sun", 9),
    "dark spot": ("sun", 9),
    "hyperpigmentation": ("sun", 10),
    "anti-aging": ("sparkle", 10),
    "anti aging": ("sparkle", 10),
    "anti-ageing": ("sparkle", 10),
    "anti-wrinkle": ("sparkle", 10),
    "wrinkle-free": ("sparkle", 10),
    "youthful": ("sparkle", 8),
    "rejuvenating": ("sparkle", 9),
    "rejuvenation": ("sparkle", 9),
    "restore": ("sparkle", 7),
    "repair": ("sparkle", 7),
    "renewal": ("sparkle", 8),
    "firming": ("sparkle", 9),
    "lifting": ("trending_up", 8),

    # ── CLOCK / SPEED / FAST ─────────────────────────────────────────────────
    "fast": ("zap", 9),
    "quick": ("zap", 9),
    "rapid": ("zap", 8),
    "instant": ("zap", 9),
    "immediately": ("zap", 8),
    "fast-acting": ("zap", 10),
    "fast acting": ("zap", 10),
    "quick-dry": ("zap", 9),
    "quick dry": ("zap", 9),
    "long-lasting": ("clock", 10),
    "long lasting": ("clock", 10),
    "24-hour": ("clock", 10),
    "24 hour": ("clock", 10),
    "all-day": ("clock", 9),
    "all day": ("clock", 9),
    "overnight": ("moon", 9),
    "12-hour": ("clock", 9),
    "12 hour": ("clock", 9),
    "8-hour": ("clock", 9),
    "48-hour": ("clock", 10),
    "lasting": ("clock", 7),
    "durable": ("shield", 8),
    "durability": ("shield", 8),
    "long-life": ("clock", 9),
    "extended": ("clock", 7),
    "time": ("clock", 5),
    "duration": ("clock", 6),
    "permanent": ("clock", 8),

    # ── BATTERY / POWER / CHARGING ───────────────────────────────────────────
    "battery life": ("battery", 10),
    "battery": ("battery", 9),
    "mah": ("battery", 10),
    "watt": ("charging", 9),
    "wh": ("charging", 8),
    "charge": ("charging", 8),
    "charging": ("charging", 9),
    "fast charging": ("charging", 10),
    "quick charge": ("charging", 10),
    "wireless charging": ("charging", 10),
    "power bank": ("battery", 10),
    "standby": ("battery", 8),
    "runtime": ("battery", 9),
    "power": ("power", 8),
    "wattage": ("power", 8),
    "voltage": ("power", 8),
    "ampere": ("power", 8),

    # ── WIFI / CONNECTIVITY / SIGNAL ─────────────────────────────────────────
    "wifi": ("wifi", 10),
    "wi-fi": ("wifi", 10),
    "wireless": ("wifi", 9),
    "internet": ("wifi", 8),
    "connectivity": ("wifi", 8),
    "connected": ("wifi", 7),
    "bluetooth": ("bluetooth", 10),
    "bt": ("bluetooth", 9),
    "nfc": ("signal", 10),
    "5g": ("signal", 10),
    "4g": ("signal", 9),
    "lte": ("signal", 9),
    "4g lte": ("signal", 10),
    "network": ("signal", 8),
    "hotspot": ("wifi", 9),
    "mesh network": ("wifi", 9),
    "dual band": ("wifi", 9),
    "2.4ghz": ("wifi", 9),
    "5ghz": ("wifi", 9),

    # ── SMARTPHONE / DISPLAY / SCREEN ────────────────────────────────────────
    "display": ("monitor", 9),
    "screen": ("monitor", 9),
    "amoled": ("monitor", 10),
    "oled": ("monitor", 10),
    "lcd": ("monitor", 9),
    "retina": ("monitor", 10),
    "hd": ("monitor", 8),
    "full hd": ("monitor", 9),
    "4k": ("monitor", 10),
    "uhd": ("monitor", 10),
    "resolution": ("monitor", 8),
    "pixel": ("monitor", 8),
    "refresh rate": ("zap", 9),
    "hz": ("zap", 8),
    "120hz": ("zap", 10),
    "touch screen": ("smartphone", 9),
    "touchscreen": ("smartphone", 9),
    "responsive": ("zap", 7),
    "high resolution": ("monitor", 9),
    "qhd": ("monitor", 9),

    # ── CAMERA / PHOTOGRAPHY ─────────────────────────────────────────────────
    "camera": ("camera", 10),
    "megapixel": ("camera", 10),
    "mp": ("camera", 9),
    "zoom": ("camera", 9),
    "optical zoom": ("camera", 10),
    "night mode": ("moon", 9),
    "photography": ("camera", 9),
    "photo": ("camera", 8),
    "video": ("camera", 8),
    "selfie": ("camera", 9),
    "front camera": ("camera", 10),
    "rear camera": ("camera", 10),
    "lens": ("camera", 9),
    "aperture": ("camera", 9),

    # ── AUDIO / SOUND / MUSIC ────────────────────────────────────────────────
    "sound": ("volume", 8),
    "audio": ("volume", 8),
    "stereo": ("headphones", 9),
    "speaker": ("volume", 9),
    "bass": ("volume", 8),
    "treble": ("volume", 8),
    "noise cancellation": ("headphones", 10),
    "noise cancelling": ("headphones", 10),
    "anc": ("headphones", 10),
    "active noise": ("headphones", 10),
    "microphone": ("volume", 9),
    "music": ("music", 10),
    "headphones": ("headphones", 10),
    "earbuds": ("headphones", 10),
    "earphones": ("headphones", 10),
    "tws": ("headphones", 10),
    "wireless earbuds": ("headphones", 10),
    "surround sound": ("headphones", 9),
    "dolby": ("volume", 9),

    # ── FITNESS / SPORTS / WELLNESS ──────────────────────────────────────────
    "fitness": ("dumbbell", 9),
    "workout": ("dumbbell", 9),
    "exercise": ("activity_run", 8),
    "gym": ("dumbbell", 10),
    "strength": ("dumbbell", 9),
    "muscle": ("flame", 9),
    "protein": ("protein", 10),
    "whey": ("protein", 10),
    "creatine": ("atom", 9),
    "bcaa": ("atom", 9),
    "pre-workout": ("zap", 9),
    "post-workout": ("heart", 8),
    "cardio": ("heartbeat", 9),
    "endurance": ("activity_run", 9),
    "stamina": ("flame", 9),
    "energy": ("flame", 9),
    "calories": ("flame", 8),
    "fat burn": ("flame", 10),
    "fat burning": ("flame", 10),
    "weight loss": ("trending_up", 9),
    "weight management": ("thermometer", 8),
    "metabolism": ("flame", 9),
    "yoga": ("activity_run", 9),
    "running": ("activity_run", 9),
    "cycling": ("bicycle", 10),
    "swimming": ("droplets", 9),
    "sport": ("activity_run", 8),
    "athletic": ("activity_run", 8),
    "performance": ("zap", 8),

    # ── TEMPERATURE / COOL / WARM ────────────────────────────────────────────
    "cooling": ("snowflake", 9),
    "cool": ("snowflake", 8),
    "temperature control": ("thermometer", 10),
    "temperature": ("thermometer", 9),
    "heating": ("flame", 9),
    "heat": ("flame", 8),
    "warm": ("sun", 7),
    "insulation": ("snowflake", 8),
    "thermal": ("thermometer", 9),
    "refrigeration": ("snowflake", 9),
    "freezer": ("snowflake", 9),
    "ice": ("snowflake", 9),
    "cold": ("snowflake", 8),

    # ── DELIVERY / SHIPPING / RETURN ─────────────────────────────────────────
    "delivery": ("truck", 9),
    "shipping": ("truck", 9),
    "free delivery": ("truck", 10),
    "free shipping": ("truck", 10),
    "express delivery": ("truck", 10),
    "next day delivery": ("truck", 10),
    "same day": ("truck", 10),
    "fast delivery": ("truck", 10),
    "tracking": ("map_pin", 9),
    "shipped": ("truck", 8),
    "dispatch": ("truck", 8),
    "returns": ("return", 10),
    "easy returns": ("return", 10),
    "return policy": ("return", 10),
    "refund": ("return", 9),
    "money back": ("return", 9),
    "exchange": ("return", 9),
    "package": ("package", 9),
    "packaging": ("package", 9),
    "gift": ("gift", 9),
    "gift wrap": ("gift", 10),
    "unboxing": ("package", 8),

    # ── PRICE / VALUE / DISCOUNT ─────────────────────────────────────────────
    "discount": ("percent", 10),
    "offer": ("tag", 9),
    "sale": ("tag", 9),
    "deal": ("tag", 9),
    "coupon": ("percent", 10),
    "savings": ("coins", 9),
    "save": ("coins", 8),
    "budget": ("coins", 8),
    "affordable": ("coins", 8),
    "value for money": ("coins", 10),
    "cost-effective": ("coins", 9),
    "cheap": ("coins", 7),
    "price": ("tag", 7),
    "promo": ("tag", 8),
    "cashback": ("return", 9),

    # ── CLOTHES / FASHION / ACCESSORIES ──────────────────────────────────────
    "fabric": ("shirt", 9),
    "cloth": ("shirt", 8),
    "cotton": ("leaf", 8),
    "polyester": ("shirt", 8),
    "wool": ("shirt", 8),
    "silk": ("shirt", 9),
    "linen": ("shirt", 8),
    "denim": ("shirt", 8),
    "leather": ("shirt", 8),
    "shirt": ("shirt", 10),
    "t-shirt": ("shirt", 10),
    "dress": ("shirt", 9),
    "jeans": ("shirt", 9),
    "jacket": ("shirt", 9),
    "coat": ("shirt", 9),
    "shoe": ("shoe", 10),
    "shoes": ("shoe", 10),
    "sneakers": ("shoe", 10),
    "boot": ("shoe", 9),
    "footwear": ("shoe", 9),
    "jewelry": ("gem", 10),
    "jewellery": ("gem", 10),
    "ring": ("gem", 9),
    "necklace": ("gem", 9),
    "bracelet": ("gem", 9),
    "watch": ("clock", 8),
    "smartwatch": ("clock", 10),
    "wearable": ("clock", 9),
    "accessory": ("gem", 7),
    "accessories": ("gem", 7),
    "handbag": ("eco_bag", 9),
    "bag": ("eco_bag", 8),
    "backpack": ("eco_bag", 9),
    "wallet": ("coins", 8),
    "sunglasses": ("eye", 10),

    # ── HOME / KITCHEN / APPLIANCE ───────────────────────────────────────────
    "home": ("home", 8),
    "kitchen": ("pot", 9),
    "cooking": ("pot", 9),
    "cookware": ("pot", 10),
    "non-stick": ("pot", 9),
    "baking": ("pot", 8),
    "microwave": ("pot", 9),
    "oven": ("pot", 9),
    "refrigerator": ("snowflake", 9),
    "fridge": ("snowflake", 9),
    "dishwasher": ("washing", 9),
    "washing machine": ("washing", 10),
    "vacuum": ("home", 9),
    "air purifier": ("leaf", 9),
    "humidifier": ("drop", 9),
    "dehumidifier": ("drop", 9),
    "air conditioner": ("snowflake", 9),
    "fan": ("zap", 7),
    "heater": ("flame", 9),
    "mattress": ("bed", 10),
    "pillow": ("bed", 9),
    "bedding": ("bed", 9),
    "furniture": ("chair", 9),
    "sofa": ("chair", 9),
    "chair": ("chair", 10),
    "table": ("chair", 8),
    "lamp": ("sun", 8),
    "lighting": ("sun", 7),
    "bulb": ("sun", 8),
    "led": ("sun", 9),

    # ── TOOL / DIY / HARDWARE ────────────────────────────────────────────────
    "tool": ("wrench", 9),
    "tools": ("wrench", 9),
    "drill": ("hammer", 9),
    "screwdriver": ("wrench", 9),
    "pliers": ("wrench", 9),
    "hardware": ("bolt", 8),
    "construction": ("hammer", 8),
    "install": ("wrench", 8),
    "installation": ("wrench", 9),
    "assembly": ("wrench", 8),
    "diy": ("hammer", 9),
    "repair": ("wrench", 8),
    "maintenance": ("wrench", 8),

    # ── PEOPLE / SOCIAL / COMMUNITY ──────────────────────────────────────────
    "family": ("users", 9),
    "kids": ("users", 8),
    "children": ("users", 8),
    "baby": ("heart", 9),
    "infant": ("heart", 9),
    "toddler": ("heart", 8),
    "elderly": ("users", 8),
    "seniors": ("users", 8),
    "couples": ("heart", 8),
    "community": ("users", 8),
    "social": ("users", 7),
    "team": ("users", 7),
    "people": ("users", 6),
    "person": ("user", 6),
    "customer": ("user", 7),

    # ── RATING / FEEDBACK / REVIEW ───────────────────────────────────────────
    "review": ("star", 7),
    "feedback": ("thumbs_up", 8),
    "recommendation": ("thumbs_up", 9),
    "recommended": ("thumbs_up", 9),
    "satisfaction": ("thumbs_up", 8),
    "happy": ("heart", 7),
    "loved": ("heart", 8),
    "popular": ("star", 8),

    # ── DATA / ANALYTICS / PERFORMANCE ──────────────────────────────────────
    "data": ("bar_chart", 8),
    "analytics": ("bar_chart", 9),
    "statistics": ("bar_chart", 9),
    "stats": ("bar_chart", 8),
    "insights": ("bar_chart", 8),
    "results": ("trending_up", 8),
    "progress": ("trending_up", 8),
    "improvement": ("trending_up", 9),
    "boost": ("trending_up", 9),
    "increase": ("trending_up", 8),
    "growth": ("trending_up", 8),
    "enhance": ("trending_up", 7),
    "enhanced": ("trending_up", 7),
    "maximize": ("trending_up", 8),
    "optimize": ("trending_up", 8),

    # ── CHEMISTRY / INGREDIENTS / LAB ────────────────────────────────────────
    "ingredient": ("flask", 7),
    "ingredients": ("flask", 7),
    "formula": ("flask", 8),
    "formulation": ("flask", 8),
    "compound": ("atom", 8),
    "chemical": ("flask", 7),
    "molecule": ("atom", 9),
    "extract": ("leaf", 7),
    "concentrate": ("flask", 7),
    "infused": ("flask", 7),
    "enriched": ("sparkle", 7),
    "fortified": ("shield", 7),

    # ── VISION / EYE CARE ────────────────────────────────────────────────────
    "eye care": ("eye", 10),
    "vision": ("eye", 9),
    "eyewear": ("eye", 9),
    "glasses": ("eye", 9),
    "contact lens": ("eye", 10),
    "anti-glare": ("eye", 10),
    "blue light": ("eye", 10),
    "blue-light blocking": ("eye", 10),
    "eyestrain": ("eye", 9),
    "visual": ("eye", 7),

    # ── SMART / TECH / AI ────────────────────────────────────────────────────
    "smart": ("zap", 8),
    "intelligent": ("atom", 9),
    "ai": ("atom", 9),
    "artificial intelligence": ("atom", 10),
    "machine learning": ("atom", 10),
    "sensor": ("antenna", 9),
    "gps": ("map_pin", 10),
    "location": ("map_pin", 8),
    "tracking": ("map_pin", 8),
    "smart home": ("home", 9),
    "iot": ("wifi", 9),
    "automation": ("zap", 9),
    "voice control": ("volume", 9),
    "alexa": ("volume", 9),
    "google assistant": ("volume", 9),
    "siri": ("phone", 8),
    "app control": ("smartphone", 9),
    "app": ("smartphone", 8),
    "remote control": ("smartphone", 9),

    # ── MEMORY / STORAGE / PROCESSOR ─────────────────────────────────────────
    "storage": ("bolt", 8),
    "memory": ("bolt", 8),
    "ram": ("bolt", 9),
    "rom": ("bolt", 9),
    "gb": ("bolt", 8),
    "tb": ("bolt", 9),
    "processor": ("zap", 9),
    "cpu": ("zap", 10),
    "gpu": ("monitor", 9),
    "chipset": ("zap", 9),
    "octa-core": ("zap", 10),
    "helio": ("zap", 9),
    "snapdragon": ("zap", 9),

    # ── NUTRITION / FOOD / SUPPLEMENT ────────────────────────────────────────
    "nutrition": ("apple", 8),
    "nutritious": ("apple", 8),
    "supplement": ("vitamin", 9),
    "capsule": ("vitamin", 9),
    "tablet": ("vitamin", 9),
    "powder": ("vitamin", 8),
    "drink": ("drop", 7),
    "juice": ("drop", 7),
    "tea": ("coffee", 8),
    "coffee": ("coffee", 10),
    "protein shake": ("protein", 10),
    "meal replacement": ("protein", 9),
    "snack": ("apple", 7),
    "fiber": ("leaf_plus", 9),
    "omega-3": ("drop", 9),
    "omega 3": ("drop", 9),
    "iron": ("shield", 8),
    "calcium": ("shield", 8),
    "zinc": ("shield", 8),
    "magnesium": ("shield", 8),
    "biotin": ("sparkle", 9),
    "collagen supplement": ("sparkle", 10),

    # ── HAIR CARE ────────────────────────────────────────────────────────────
    "hair": ("scissors", 8),
    "hair care": ("scissors", 9),
    "shampoo": ("drop", 9),
    "conditioner": ("drop", 9),
    "hair mask": ("drop", 9),
    "hair oil": ("drop", 9),
    "hair growth": ("trending_up", 10),
    "hair fall": ("leaf", 9),
    "dandruff": ("leaf", 9),
    "scalp": ("drop", 8),
    "hair color": ("palette", 9),
    "hair dye": ("palette", 9),
    "keratin": ("sparkle", 9),
    "shine": ("sparkle", 8),
    "smooth": ("sparkle", 7),
    "frizz": ("leaf", 8),
    "frizz-free": ("leaf", 9),
    "anti-frizz": ("leaf", 9),

    # ── SKIN CARE / FACE ─────────────────────────────────────────────────────
    "skin": ("cream", 8),
    "skincare": ("cream", 9),
    "face wash": ("drop", 10),
    "facewash": ("drop", 10),
    "toner": ("drop", 9),
    "serum": ("sparkle", 10),
    "face serum": ("sparkle", 10),
    "sunscreen": ("sun", 10),
    "acne": ("shield", 9),
    "pimple": ("shield", 9),
    "oily skin": ("drop", 9),
    "dry skin": ("drop", 9),
    "sensitive skin": ("shield", 9),
    "pores": ("drop", 8),
    "exfoliate": ("sparkle", 9),
    "exfoliant": ("sparkle", 9),
    "scrub": ("sparkle", 8),
    "mask": ("cream", 8),
    "foundation": ("palette", 9),
    "concealer": ("palette", 9),
    "lipstick": ("palette", 10),
    "mascara": ("eye", 10),
    "eyeliner": ("eye", 10),
    "eyeshadow": ("eye", 10),
    "perfume": ("sparkle", 9),
    "deodorant": ("shield", 9),
}


# ─────────────────────────────────────────────────────────────────────────────
# MATCHING ENGINE
# ─────────────────────────────────────────────────────────────────────────────

def match_icon(text: str) -> str:
    """
    Match the best SVG icon for a given feature/benefit text.

    Algorithm:
    1. Normalize and tokenize the text
    2. Check all ICON_MAP entries against the text (longest match wins ties)
    3. Among all matches, pick the one with highest priority
    4. If no match, return default icon

    Args:
        text: Feature/benefit text (e.g., "Long-lasting 24-hour protection")

    Returns:
        Inline SVG string ready to embed in HTML
    """
    if not text:
        return _SVG_LIBRARY["default"]

    normalized = text.lower().strip()
    best_icon_key = None
    best_priority = -1
    best_match_len = 0

    for keyword, (icon_key, priority) in ICON_MAP.items():
        kw_lower = keyword.lower()
        if kw_lower in normalized:
            # Among same priority, prefer longer (more specific) keyword matches
            match_len = len(kw_lower)
            if priority > best_priority or (priority == best_priority and match_len > best_match_len):
                best_priority = priority
                best_icon_key = icon_key
                best_match_len = match_len

    if best_icon_key and best_icon_key in _SVG_LIBRARY:
        logger.debug(f"Icon match for '{text[:40]}': key='{best_icon_key}' priority={best_priority}")
        return _SVG_LIBRARY[best_icon_key]

    logger.debug(f"No icon match for '{text[:40]}' — using default")
    return _SVG_LIBRARY["default"]


def match_icon_key(text: str) -> str:
    """Returns the icon key name (not SVG) for a given text — useful for debugging."""
    if not text:
        return "default"
    normalized = text.lower().strip()
    best_key = "default"
    best_priority = -1
    best_match_len = 0
    for keyword, (icon_key, priority) in ICON_MAP.items():
        kw_lower = keyword.lower()
        if kw_lower in normalized:
            match_len = len(kw_lower)
            if priority > best_priority or (priority == best_priority and match_len > best_match_len):
                best_priority = priority
                best_key = icon_key
                best_match_len = match_len
    return best_key


def get_svg(icon_key: str) -> str:
    """Get an SVG string directly by key name."""
    return _SVG_LIBRARY.get(icon_key, _SVG_LIBRARY["default"])


# ─────────────────────────────────────────────────────────────────────────────
# PUBLIC API
# ─────────────────────────────────────────────────────────────────────────────

def build_overlay_structure(features: List[str], title: str = "Key Benefits") -> Dict:
    """
    Build the complete overlay JSON payload, auto-assigning icons to each feature.

    Args:
        features: List of feature/benefit strings
        title:    Title/heading for the overlay card

    Returns:
        {
            "title": "Key Benefits",
            "features": [
                {"text": "Premium Stainless Steel", "icon": "<svg.../>"},
                ...
            ]
        }
    """
    feature_list = []
    seen_keys: Dict[str, int] = {}  # avoid 4 identical icons in a row

    for raw in features:
        text = raw.strip().lstrip("•-* ").strip()
        if not text:
            continue

        icon_key = match_icon_key(text)

        # If same icon used 3+ times already, try to find next-best different icon
        if seen_keys.get(icon_key, 0) >= 3:
            # Fallback: pick check_circle or default
            alt_key = "check_circle" if icon_key != "check_circle" else "sparkle"
            svg = _SVG_LIBRARY.get(alt_key, _SVG_LIBRARY["default"])
            seen_keys[alt_key] = seen_keys.get(alt_key, 0) + 1
            logger.debug(f"Icon diversity fallback: '{icon_key}' → '{alt_key}' for text '{text[:30]}'")
        else:
            svg = _SVG_LIBRARY.get(icon_key, _SVG_LIBRARY["default"])
            seen_keys[icon_key] = seen_keys.get(icon_key, 0) + 1

        feature_list.append({"text": text, "icon": svg})

    logger.info(
        f"🎨 build_overlay_structure: title='{title}', "
        f"{len(feature_list)} features, icons: {[match_icon_key(f['text']) for f in feature_list]}"
    )

    return {
        "title": title,
        "features": feature_list,
    }


def enrich_bullets(bullets: List[Dict]) -> List[Dict]:
    """
    Add icon SVG to an existing list of bullet dicts that may have no icon.
    Used to upgrade old bullet format to icon-enriched format.

    Args:
        bullets: [{"text": "...", ...}, ...]

    Returns:
        [{"text": "...", "icon_svg_content": "<svg.../>", ...}, ...]
    """
    enriched = []
    for b in bullets:
        text = b.get("text", b.get("content", ""))
        existing_svg = b.get("icon_svg_content") or b.get("icon_svg_path")
        if not existing_svg:
            b = dict(b)
            b["icon_svg_content"] = match_icon(text)
        enriched.append(b)
    return enriched

"""
Build Heart in Draft Mode — letters by Ayaan.

Extracts all 23 blog posts and author/image assets from the official
Heart in Draft Mode source repository:
  C:\\Users\\letsm\\Downloads\\MY ALL SITES [ SELF-HOSTED]\\Blog Site\\justin3go.com\\docs

Applies them to the cloned editorial Framer design (from ../the-draft),
rebrands every page, builds all 23 letter pages + 23-row archive + About +
Sign up + JSON index (posts.json), and removes Framer's hardcoded React
hydration so all 23 posts render directly with lightweight vanilla JS.
"""

from __future__ import annotations

import hashlib
import html as html_lib
import json
import re
import shutil
import ssl
import unicodedata
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple

from bs4 import BeautifulSoup, Tag

SOURCE_BLOG_DOCS = Path(
    r"C:\Users\letsm\Downloads\MY ALL SITES [ SELF-HOSTED]\Blog Site\justin3go.com\docs"
)
SOURCE_POSTS_DIR = SOURCE_BLOG_DOCS / "en" / "posts"
SOURCE_PUBLIC_DIR = SOURCE_BLOG_DOCS / "public"
TEMPLATE_DIR = Path(r"c:\Users\letsm\Downloads\game\the-draft")
OUTPUT_DIR = Path(__file__).resolve().parent

SITE_NAME = "Heart in Draft Mode"
SITE_URL = "https://heartindraftmode.me"
AUTHOR_NAME = "Ayaan"
AUTHOR_LOCATION = "Kolkata, India"
AUTHOR_EMAIL = "teamoayaan@gmail.com"
SOCIAL_INSTAGRAM = "https://www.instagram.com/aareeray/?utm_source=ig_web_button_share_sheet"
SOCIAL_X = "https://x.com/aareeray"
SOCIAL_GITHUB = "https://github.com/aslam-byte"
INDEXNOW_KEY = "a7e8501c9b4f2d3e8c1a6f40b5d9e217"

PUBLISHED_BOOKS = [
    {
        "num": "VOL. I",
        "title": "Esho Amar Shohore | এসো আমার শহরে",
        "cover_title": "Esho Amar\nShohore",
        "cover_sub": "এসো আমার শহরে",
        "author": "by Ayaan",
        "language": "Bengali · English Edition",
        "blurb": "An invitation into a quiet city of late-night memories, unspoken longing, and letters written along familiar lanes.",
        "spine_bg": "linear-gradient(155deg, #9E3317 0%, #6A1F0D 62%, #471206 100%)",
        "spine_ink": "#FBF7F3",
        "accent": "#F3C391",
        "spineW": 44,
        "h": 325,
        "rotZ": -2.0,
        "color": "#8B2B13",
        "textColor": "#FBF7F3",
        "isMain": False,
        "img": "/images/books/esho-amar-shohore.jpg",
        "links": [
            {"label": "Amazon", "url": "https://www.amazon.in/dp/9368031363", "primary": True},
            {"label": "Flipkart", "url": "https://www.flipkart.com/esho-amar-shohore/p/itm0dbf93f0f3158?pid=9789368031369", "primary": False},
        ],
    },
    {
        "num": "VOL. II",
        "title": "I Was There, But I Was Never Home",
        "cover_title": "I Was There,\nBut I Was\nNever Home",
        "cover_sub": "Reflections on Solitude & Distance",
        "author": "by MD ASLAM",
        "language": "English · Paperback Edition",
        "blurb": "On occupying crowded rooms while carrying an unseen absence—prose about estrangement, quiet endurance, and returning to oneself.",
        "spine_bg": "linear-gradient(155deg, #252B3B 0%, #151822 65%, #0D0F16 100%)",
        "spine_ink": "#F7F3EE",
        "accent": "#D4C6B4",
        "spineW": 54,
        "h": 355,
        "rotZ": 0,
        "color": "#192041",
        "textColor": "#FBF7F3",
        "isMain": True,
        "img": "/images/books/i-was-there-never-home.jpg",
        "links": [
            {"label": "Amazon", "url": "https://www.amazon.in/dp/9370462279", "primary": True},
            {"label": "Flipkart", "url": "https://www.flipkart.com/there-never-home/p/itm5e2e2a2d1135a", "primary": False},
        ],
    },
    {
        "num": "VOL. III",
        "title": "I WILL LOVE YOU AS LONG AS LIFE LETS ME",
        "cover_title": "I Will Love You\nAs Long As Life\nLets Me",
        "cover_sub": "Unconditional Devotion in Verse & Prose",
        "author": "by Ayaan",
        "language": "Paperback & Ebook Edition",
        "blurb": "A tender chronicle of patience, devotion, and promises whispered against time—available in print paperback and digital ebook editions.",
        "spine_bg": "linear-gradient(155deg, #2A4036 0%, #1A2922 64%, #101A15 100%)",
        "spine_ink": "#FBF7F3",
        "accent": "#E6CFA6",
        "spineW": 48,
        "h": 338,
        "rotZ": 2.2,
        "color": "#23392F",
        "textColor": "#FBF7F3",
        "isMain": False,
        "img": "/images/books/i-will-love-you.jpg",
        "links": [
            {"label": "Pothi Paperback", "url": "https://store.pothi.com/book/ayaan-i-will-love-you-long-life-lets-me/", "primary": True},
            {"label": "Pothi Ebook", "url": "https://store.pothi.com/book/ebook-ayaan-i-will-love-you-long-life-lets-me/", "primary": False},
        ],
    },
]

MONER_MAYA_SERIES = [
    "unfinished-love-architecture",
    "a-moment-or-life",
    "nirabatar-nil-dewal",
    "rupantarer-antarale-o-sattar-avokhoy",
    "obhimaner-godhuli",
    "obhimaner-godhuli-part-2",
    "harano-alor-prohore",
    "bidhatar-nirabata-o-saralatar-danda",
]

COVER_IMAGES = [
    "/images/yN6FygPaHMelgtt9Kx2wQMPL80.jpg?width=2400&height=1536",
    "/images/WmGiRA8t97CmsCcuUp0WbUEs7MM.jpg?width=2400&height=3600",
    "/images/eWyjzI1r4KGRNWz51Icbljbiubw.jpg?width=2400&height=1600",
    "/images/rpV1TWVKWKsNDBd4XwA43KDP38.jpg?width=2400&height=1600",
    "/images/gh1B2kEvKbfcOglTeyCVos5Ahc.jpg?width=2400&height=4276",
    "/images/IbAZH9kuCGTtejFwdvuMoZNU.jpg?width=2400&height=1600",
]

EXTERNAL_MEDIA = {
    "https://i.gifer.com/GAMC.gif": "images/gifer-gamc.gif",
    "https://i.gifer.com/7GHO.gif": "images/gifer-7gho.gif",
}

TOPIC_HUBS = [
    {
        "slug": "bengali-blog",
        "path": "/topics/bengali-blog",
        "label": "Bangla Blog · বাংলা ব্লগ",
        "title": "Bangla Blog — বাংলা ব্লগ, গল্প ও প্রবন্ধ | Heart in Draft Mode by Ayaan",
        "h1": "Bangla Blog · বাংলা ব্লগ (Bengali Stories & Reflections)",
        "lang": "bn",
        "description": "Heart in Draft Mode — India's intimate Bengali & bilingual literary blog (বাংলা ব্লগ) from Kolkata by Ayaan. Read Bengali short stories, premer golpo, opinions, and soliloquies.",
        "intro": (
            "স্বাগতম Heart in Draft Mode-এর বাংলা ব্লগ (Bangla Blog) সংকলনে। কলকাতার প্রেক্ষাপটে লেখা "
            "আধুনিক বাংলা ছোট গল্প, প্রেমের গল্প, নীরব অভিমান, সম্পর্কের মনোবিজ্ঞান এবং আত্মকথনমূলক "
            "গদ্যের এক নিভৃত সংগ্রহশালা এটি—যেখানে প্রতিটি লেখা সাজানো হয়েছে মন ও স্মৃতির সূক্ষ্ম অনুভূতিতে।"
        ),
        "keywords": "bengali blog, bangla blog, বাংলা ব্লগ, famous bangla blogs, bengali opinion blogs, kolkata bengali blog, Ayaan, aareeray",
        "slugs": {
            "bidhatar-nirabata-o-saralatar-danda", "harano-alor-prohore",
            "obhimaner-godhuli-part-2", "obhimaner-godhuli",
            "nirabatar-nil-dewal", "rupantarer-antarale-o-sattar-avokhoy",
            "a-moment-or-life", "unfinished-love-architecture",
            "i-will-love-you-like-sunflower", "if-i-don-t-believe-in-love",
            "a-quiet-hunger", "architecture-of-intimacy-bengali",
            "you-are-my-fundamental-right",
        },
        "tag_hints": {"Bengali Literature", "Bengali Novel", "Bengali Essay", "ভালোবাসার চিঠি", "পুরুষের একাকীত্ব", "বিবাহ দর্শন", "মনের মায়া"},
    },
    {
        "slug": "bangla-premer-golpo",
        "path": "/topics/bangla-premer-golpo",
        "label": "বাংলা প্রেমের গল্প",
        "title": "বাংলা প্রেমের গল্প ও ভালোবাসার চিঠি — Premer Golpo | Bangla Blog by Ayaan",
        "h1": "বাংলা প্রেমের গল্প ও চিঠি (Bangla Premer Golpo)",
        "lang": "bn",
        "description": "হৃদয়ছোঁয়া বাংলা প্রেমের গল্প (Bangla Premer Golpo), অভিমানের উপাখ্যান, সাহিত্যিক ভালোবাসার চিঠি ও আধুনিক বাংলা অনুভূতির সংকলন — অয়ান (Ayaan)।",
        "intro": (
            "বাংলা প্রেমের গল্প মানে কেবল মিলনের সহজ উপাখ্যান নয়; তাতে মিশে থাকে না-বলা অভিমান, "
            "নীরব অপেক্ষা, তিলোত্তমার শহরের ধূসর বিকেল এবং চিরন্তন ভালোবাসার গভীর দর্শন। Heart in Draft Mode-এর "
            "এই বিভাগে সংকলিত হয়েছে বাংলা রোমান্টিক গল্প, দীর্ঘ চিঠি এবং আধুনিক সম্পর্কের টানাপোড়েন নিয়ে লেখা গদ্য।"
        ),
        "keywords": "বাংলা প্রেমের গল্প, bengali premer golpo, premer golpo, bangla romantic golpo, bengali love stories, মনের মায়া, তিলোত্তমা",
        "slugs": {
            "obhimaner-godhuli-part-2", "obhimaner-godhuli", "nirabatar-nil-dewal",
            "rupantarer-antarale-o-sattar-avokhoy", "a-moment-or-life",
            "unfinished-love-architecture", "i-will-love-you-like-sunflower",
            "architecture-of-intimacy-bengali",
        },
        "tag_hints": {"Bengali Literature", "Bengali Novel", "Bengali Essay", "ভালোবাসার চিঠি", "Bengali Poetry"},
    },
    {
        "slug": "romantic-golpo",
        "path": "/topics/romantic-golpo",
        "label": "Romantic Golpo",
        "title": "Romantic Golpo — রোমান্টিক বাংলা গল্প, প্রেমের চিঠি ও কবিতা | Ayaan",
        "h1": "Romantic Golpo & Love Stories (রোমান্টিক গল্প)",
        "lang": "bn",
        "description": "Read Romantic Golpo (রোমান্টিক গল্প), slow-burn Bengali & English love stories, soulful love letters, and romantic shayari by Ayaan.",
        "intro": (
            "Selected romantic golpo and love letters exploring quiet tenderness, unforgettable longing, and deep "
            "devotion across Bengali, English, and Hindi. Each piece is written like an intimate late-night draft rather "
            "than hurried fiction."
        ),
        "keywords": "romantic golpo, bangla romantic golpo, রোমান্টিক গল্প, premer golpo, romantic bengali story, love story bangla",
        "slugs": {
            "a-moment-or-life", "i-will-love-you-like-sunflower", "nirabatar-nil-dewal",
            "unfinished-love-architecture", "men-in-love", "agar-suru-se-suru",
            "dil-ke-do-kinare-apnapan-ya-azaadi", "the-longing-for-authentic-love-a-soul-s-declaration",
            "you-are-my-fundamental-right", "letter-to-the-nameless-a-philosophy-of-anonymous-longing",
            "falling-in-love-twice-the-turkish-wisdom-of-real-romance",
        },
        "tag_hints": {"Romantic Poetry", "Love Poetry", "Romantic Philosophy", "Deep Love", "Authentic Love"},
    },
    {
        "slug": "choto-golpo",
        "path": "/topics/choto-golpo",
        "label": "বাংলা ছোট গল্প",
        "title": "বাংলা ছোট গল্প (Bangla Choto Golpo) — আধুনিক সাহিত্যিক গদ্য | Ayaan",
        "h1": "বাংলা ছোট গল্প (Bangla Choto Golpo)",
        "lang": "bn",
        "description": "আধুনিক বাংলা ছোট গল্প (Bangla Choto Golpo), নীরবতার নীল দেওয়াল, রূপান্তরের অন্তরালে, অভিমানের গোধূলি ও অসমাপ্ত ভালোবাসার স্থাপত্য — Ayaan।",
        "intro": (
            "জীবনের ছোট ছোট মুহূর্ত, কলকাতার বৃষ্টির বিকেল, এক কাপ ঠান্ডা কফি আর হৃদয়ের ভেতরকার না-বলা "
            "গল্পগুলো নিয়ে রচিত বাংলা ছোট গল্পের আসর। সহজ ভাষায় গভীর মানবিক অনুভূতি এবং সাহিত্যিক পরিমিতিবোধ "
            "এই প্রতিটি ছোট গল্পের মূল প্রাণ।"
        ),
        "keywords": "বাংলা ছোট গল্প, choto golpo, bangla choto golpo, bengali short story, গল্প সংকলন",
        "slugs": {
            "nirabatar-nil-dewal", "rupantarer-antarale-o-sattar-avokhoy",
            "a-moment-or-life", "unfinished-love-architecture",
            "obhimaner-godhuli", "obhimaner-godhuli-part-2",
            "harano-alor-prohore", "bidhatar-nirabata-o-saralatar-danda",
        },
        "tag_hints": {"Bengali Novel", "Bengali Essay", "Bengali Literature"},
    },
    {
        "slug": "ekakitwa-o-biraho",
        "path": "/topics/ekakitwa-o-biraho",
        "label": "বিরহ ও একাকীত্ব",
        "title": "বিরহ, অভিমান ও পুরুষের একাকীত্ব — বাংলা গল্প ও আত্মকথন | Ayaan",
        "h1": "বিরহ, অভিমান ও একাকীত্ব (Heartbreak & Solitude)",
        "lang": "bn",
        "description": "পুরুষের একাকীত্ব, বিশ্বাসঘাতকতা, বাংলা অভিমানের গল্প, নিঃসঙ্গতার শতবর্ষ এবং ভাঙা হৃদয়ের আত্মকথন — Heart in Draft Mode।",
        "intro": (
            "মানুষ যখন সবটুকু উজাড় করে ভালোবেসেও শূন্য হাতে ফিরে আসে, তখন জন্ম নেয় এক নীরব একাকীত্ব। "
            "এই সংকলনে রয়েছে বাংলা বিরহের গল্প, পুরুষের একাকীত্ব নিয়ে লেখা আত্মকথন, অভিমানের গোধূলি, "
            "এবং হারিয়ে যাওয়া আলোর প্রহরে নিজের অস্তিত্বকে খুঁজে নেওয়ার দীর্ঘ স্বগতোক্তি।"
        ),
        "keywords": "বাংলা বিরহের গল্প, পুরুষের একাকীত্ব, বাংলা অভিমানের গল্প, heartbreak essays, loneliness bengali story, sad golpo",
        "slugs": {
            "bidhatar-nirabata-o-saralatar-danda", "harano-alor-prohore",
            "obhimaner-godhuli-part-2", "obhimaner-godhuli",
            "if-i-don-t-believe-in-love", "a-quiet-hunger",
            "the-archaeology-of-fools-love-s-cruelest-education",
            "the-geography-of-loneliness-when-love-seems-to-bypass-you",
        },
        "tag_hints": {"Soliloquy", "Heartbreak", "Loneliness", "পুরুষের একাকীত্ব", "Unrequited Love", "বিশ্বাসঘাতকতা"},
    },
    {
        "slug": "moner-maya",
        "path": "/topics/moner-maya",
        "label": "মনের মায়া সিরিজ",
        "title": "মনের মায়া ও তিলোত্তমা সিরিজ — ধারাবাহিক বাংলা আখ্যান | Ayaan",
        "h1": "মনের মায়া সিরিজ · তিলোত্তমা (Moner Maya Series)",
        "lang": "bn",
        "description": "তিলোত্তমা, নীরবতার নীল দেওয়াল, রূপান্তরের অন্তরালে ও অভিমানের গোধূলি সহ অয়ানের ধারাবাহিক 'মনের মায়া' সিরিজের সমস্ত পর্ব।",
        "intro": (
            "‘মনের মায়া’ সিরিজটি গড়ে উঠেছে স্মৃতি, তিলোত্তমার অদৃশ্য উপস্থিতি, সময়ের নির্মম দূরত্ব এবং "
            "নীরবতার ভেতর জমে থাকা অপূর্ণ কথোপকথন নিয়ে। নীরবতার নীল দেওয়াল থেকে শুরু করে অভিমানের গোধূলি "
            "এবং বিধাতার নীরবতা পর্যন্ত প্রতিটি অধ্যায় এখানে পরপর সাজানো হয়েছে।"
        ),
        "keywords": "মনের মায়া, মনোর মায়া, তিলোত্তমা গল্প, Moner Maya, Tilottama story, অভিমানের গোধূলি, নীরবতার নীল দেওয়াল",
        "slugs": {
            "bidhatar-nirabata-o-saralatar-danda", "harano-alor-prohore",
            "obhimaner-godhuli-part-2", "obhimaner-godhuli",
            "nirabatar-nil-dewal", "rupantarer-antarale-o-sattar-avokhoy",
            "a-moment-or-life", "unfinished-love-architecture",
        },
        "tag_hints": {"মনের মায়া", "Moner Maya", "Tilottama"},
    },
    {
        "slug": "bengali-opinion-blog",
        "path": "/topics/bengali-opinion-blog",
        "label": "Opinion & Essays · মতামত",
        "title": "Bengali Opinion Blog & Philosophical Reflections — বাংলা মতামত ও প্রবন্ধ | Ayaan",
        "h1": "Bengali Opinion & Reflection Blog (বাংলা মতামত)",
        "lang": "bn",
        "description": "Thoughtful Bengali opinion pieces and philosophical reflections on modern love, solitude, conscience, and mental fatigue from Kolkata by Ayaan.",
        "intro": (
            "Candid personal essays and opinion pieces examining love, betrayal, loneliness, self-respect, and modern "
            "relationships. Blending Bengali literary tradition with crisp contemporary reflection."
        ),
        "keywords": "bengali opinion blogs, bangla opinion blog, বাংলা মতামত, বাংলা প্রবন্ধ, bengali personal essays, Ayaan",
        "slugs": {
            "bidhatar-nirabata-o-saralatar-danda", "harano-alor-prohore",
            "architecture-of-intimacy-bengali", "if-i-don-t-believe-in-love",
            "a-quiet-hunger", "unfinished-love-architecture", "a-moment-or-life",
        },
        "tag_hints": {"Philosophical Reflection", "Philosophical Literature", "বিবাহ দর্শন", "Mental Health"},
    },
    {
        "slug": "love-philosophy",
        "path": "/topics/love-philosophy",
        "label": "Love & Intimacy Philosophy",
        "title": "Philosophy of Love, Intimacy & Marriage — Essays by Ayaan",
        "h1": "Philosophy of Love, Intimacy & Marriage",
        "lang": "en",
        "description": "Long-form philosophical essays by Ayaan on emotional maturity, marriage as sacred architecture, compatibility, and existential intimacy.",
        "intro": (
            "Beyond infatuation lies the quiet discipline of choosing someone intentionally. This archive gathers "
            "Ayaan's philosophical essays on relational psychology, emotional depth, the chemistry of compatibility, "
            "and why real intimacy endures beyond the wedding."
        ),
        "keywords": "love philosophy essays, marriage philosophy, relational psychology, intimacy essays, Heart in Draft Mode",
        "slugs": {
            "architecture-of-intimacy-bengali",
            "the-architecture-of-intimacy-a-philosophy-of-marital-being",
            "the-alchemy-of-desire-when-bodies-meet-souls",
            "the-onion-paradox-on-being-completely-known-and-still-mysterious",
            "the-hierarchy-of-desire", "priority-the-invisible-language-of-life",
            "beyond-the-wedding-where-true-love-begins",
            "falling-in-love-twice-the-turkish-wisdom-of-real-romance",
            "the-chemistry-of-compatibility-why-love-cannot-be-forced",
        },
        "tag_hints": {"Love Philosophy", "Marriage Philosophy", "Desire Philosophy", "বিবাহ দর্শন", "অস্তিত্ববাদী প্রেম"},
    },
    {
        "slug": "relationship-psychology",
        "path": "/topics/relationship-psychology",
        "label": "সম্পর্কের মনোবিজ্ঞান",
        "title": "Relationship Psychology & Maturity — সম্পর্কের মনোবিজ্ঞান | Ayaan",
        "h1": "Relationship Psychology & Emotional Depth (সম্পর্কের মনোবিজ্ঞান)",
        "lang": "en",
        "description": "Essays exploring emotional maturity, compatibility, desire vs priority, and relational psychology in love and marriage by Ayaan.",
        "intro": (
            "Why do two hearts sometimes miss each other despite intense feeling? These essays unpack priority, "
            "compatibility, attachment, and the quiet psychology that sustains or breaks human bonds."
        ),
        "keywords": "সম্পর্কের মনোবিজ্ঞান, relationship psychology essays, emotional maturity love, compatibility philosophy",
        "slugs": {
            "the-hierarchy-of-desire", "priority-the-invisible-language-of-life",
            "the-onion-paradox-on-being-completely-known-and-still-mysterious",
            "beyond-the-wedding-where-true-love-begins",
            "falling-in-love-twice-the-turkish-wisdom-of-real-romance",
            "the-chemistry-of-compatibility-why-love-cannot-be-forced",
            "architecture-of-intimacy-bengali",
        },
        "tag_hints": {"Relational Psychology", "Relationship Psychology", "সম্পর্কের মনোবিজ্ঞান", "Emotional Intelligence"},
    },
    {
        "slug": "mental-health-and-solitude",
        "path": "/topics/mental-health-and-solitude",
        "label": "মানসিক ক্লান্তি ও আত্মকথন",
        "title": "Burnout, Anxiety & Quiet Survival — মানসিক ক্লান্তি ও আত্মকথন | Ayaan",
        "h1": "Burnout, Anxiety & Quiet Survival (মানসিক ক্লান্তি)",
        "lang": "bn",
        "description": "Unfiltered soliloquies on burnout, anxiety, silent grief, self-doubt, and choosing to endure — written in Bengali and English by Ayaan.",
        "intro": (
            "Honest writing about the invisible weight behind ordinary days: burnout, persistent sadness, isolation "
            "inside crowded rooms, and finding reasons to keep breathing through the longest night."
        ),
        "keywords": "মানসিক অবসাদ, বার্নআউট বাংলা, burnout anxiety bengali blog, mental health soliloquy, depression essay",
        "slugs": {
            "bidhatar-nirabata-o-saralatar-danda", "harano-alor-prohore",
            "if-i-don-t-believe-in-love", "a-quiet-hunger",
            "the-geography-of-loneliness-when-love-seems-to-bypass-you",
            "the-archaeology-of-fools-love-s-cruelest-education",
        },
        "tag_hints": {"Mental Health", "Loneliness", "Vulnerability", "আত্মিক দহন"},
    },
    {
        "slug": "bhalobashar-chithi",
        "path": "/topics/bhalobashar-chithi",
        "label": "ভালোবাসার চিঠি",
        "title": "ভালোবাসার চিঠি — Bengali & English Love Letters by Ayaan",
        "h1": "ভালোবাসার চিঠি (Unsent Love Letters)",
        "lang": "bn",
        "description": "আবেগঘন বাংলা ভালোবাসার চিঠি (Bhalobashar Chithi), সূর্যমুখীর প্রতিজ্ঞা ও নামহীন প্রিয়তমার উদ্দেশে লেখা চিঠি — Heart in Draft Mode।",
        "intro": (
            "চিঠির মতো করে লেখা কিছু কথা, যেগুলো কখনো পাঠানো হয়নি কিংবা পাঠানোর আগেই সময়ের ওপারে চলে গেছে। "
            "সূর্যমুখীর মতো ভালোবাসা থেকে অভিমানের গোধূলি পর্যন্ত প্রতিটি চিঠি এখানে সঞ্চিত আছে।"
        ),
        "keywords": "ভালোবাসার চিঠি, bangla love letter, bhalobashar chithi, চিঠি কাউকে মিস করার, unsent love letters",
        "slugs": {
            "i-will-love-you-like-sunflower",
            "letter-to-the-nameless-a-philosophy-of-anonymous-longing",
            "you-are-my-fundamental-right",
            "the-longing-for-authentic-love-a-soul-s-declaration",
            "a-moment-or-life", "obhimaner-godhuli", "obhimaner-godhuli-part-2",
        },
        "tag_hints": {"ভালোবাসার চিঠি", "Love Letters", "অপেক্ষা"},
    },
    {
        "slug": "shayari-o-premer-kabita",
        "path": "/topics/shayari-o-premer-kabita",
        "label": "Poetry & Shayari",
        "title": "Romantic Poetry, Urdu Shayari & Poetic Letters — Ayaan",
        "h1": "Romantic Poetry, Shayari & Poetic Love Letters",
        "lang": "en",
        "description": "Bengali, Hindi/Urdu, and English romantic poetry, shayari, and lyrical love letters written by Ayaan on Heart in Draft Mode.",
        "intro": (
            "Poetic confessions written across English, Bengali, and Hinglish/Urdu: from Dil Ke Do Kinare and "
            "Agar Shuru Se Shuru to sunflowers and sleepless letters to the nameless. Every piece here balances "
            "self-respect, devotion, and lyrical longing."
        ),
        "keywords": "bengali love poem, hindi shayari prose, romantic poetry Ayaan, Dil Ke Do Kinare, Agar Shuru Se Shuru",
        "slugs": {
            "dil-ke-do-kinare-apnapan-ya-azaadi", "agar-suru-se-suru",
            "men-in-love", "i-will-love-you-like-sunflower",
            "the-longing-for-authentic-love-a-soul-s-declaration",
            "you-are-my-fundamental-right",
            "letter-to-the-nameless-a-philosophy-of-anonymous-longing",
        },
        "tag_hints": {"Shayari & Prose", "Urdu Poetry", "Love Poetry", "Romantic Poetry", "Poetic Longing"},
    },
]

TAG_SLUG_OVERRIDES = {
    "মনের মায়া": "moner-maya-bengali",
    "অস্তিত্ববাদী প্রেম": "astitwabadi-prem",
    "অভিমানের গোধূলি": "obhimaner-godhuli-tag",
    "পুরুষের একাকীত্ব": "purusher-ekakitwa",
    "অপেক্ষা": "opekkha-waiting",
    "বিশ্বাসঘাতকতা": "bishwasghatokota-betrayal",
    "সম্পর্কের মনোবিজ্ঞান": "somporker-monobigyan",
    "ভালোবাসার চিঠি": "bhalobashar-chithi-tag",
    "বিবাহ দর্শন": "bibaho-darshan",
    "হারানো আলোর প্রহরে": "harano-alor-prohore-tag",
    "বিধাতার নীরবতা ও সরলতার দণ্ড": "bidhatar-nirabata-tag",
    "সরলতার দণ্ড": "saralatar-danda",
    "নীরবতার নীল দেওয়াল": "nirabatar-nil-dewal-tag",
}


def tag_to_slug(tag: str) -> str:
    if tag in TAG_SLUG_OVERRIDES:
        return TAG_SLUG_OVERRIDES[tag]
    s = slugify(tag)
    if s == "letter":
        h = abs(hash(tag)) % 100000
        return f"tag-{h}"
    return s


def build_tag_groups(posts: List[Dict[str, object]]) -> List[Dict[str, object]]:
    by_tag: Dict[str, List[Dict[str, object]]] = {}
    for p in posts:
        for t in (p.get("tags") or []):
            ts = str(t).strip()
            if ts:
                by_tag.setdefault(ts, []).append(p)
    groups: List[Dict[str, object]] = []
    used_slugs: set[str] = set()
    for tag, tposts in sorted(by_tag.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        if len(tposts) < 2:
            continue
        tslug = tag_to_slug(tag)
        if tslug in used_slugs:
            continue
        used_slugs.add(tslug)
        groups.append({
            "tag": tag,
            "slug": tslug,
            "path": f"/tags/{tslug}",
            "lang": detect_post_lang(tag),
            "posts": tposts,
        })
    return groups


def detect_post_lang(text: str) -> str:
    if not text:
        return "en"
    bn_chars = sum(1 for ch in text if "\u0980" <= ch <= "\u09FF")
    alpha_chars = sum(1 for ch in text if ch.isalpha())
    return "bn" if alpha_chars > 0 and (bn_chars / alpha_chars) >= 0.15 else "en"


def hubs_for_post(post: Dict[str, object]) -> List[Dict[str, object]]:
    slug = str(post.get("slug") or "")
    tags = set(str(t) for t in (post.get("tags") or []))
    matched = []
    for hub in TOPIC_HUBS:
        if slug in hub["slugs"] or bool(tags & hub["tag_hints"]):
            matched.append(hub)
    if not matched:
        matched.append(TOPIC_HUBS[3])
    return matched


def related_posts_for(post: Dict[str, object], posts: List[Dict[str, object]], limit: int = 3) -> List[Dict[str, object]]:
    slug = str(post.get("slug") or "")
    my_tags = set(str(t) for t in (post.get("tags") or []))
    my_hubs = {str(h["slug"]) for h in hubs_for_post(post)}
    scored: List[Tuple[int, Dict[str, object]]] = []
    for cand in posts:
        if cand["slug"] == slug:
            continue
        c_tags = set(str(t) for t in (cand.get("tags") or []))
        c_hubs = {str(h["slug"]) for h in hubs_for_post(cand)}
        score = len(my_tags & c_tags) * 3 + len(my_hubs & c_hubs) * 2
        if cand.get("lang") == post.get("lang"):
            score += 2
        scored.append((score, cand))
    scored.sort(key=lambda item: (-item[0], str(item[1].get("sort_key") or item[1]["date"])), reverse=False)
    return [c for _, c in scored[:limit]]


def download_optional(url: str, rel_dest: str) -> None:
    dest = OUTPUT_DIR / rel_dest
    if dest.exists():
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        ctx = ssl.create_default_context()
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, context=ctx, timeout=15) as resp:
            dest.write_bytes(resp.read())
        print(f"  [DL] {rel_dest} <- {url}")
    except Exception as exc:
        print(f"  [WARN] Could not download {url}: {exc}")


def slugify(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    return text or "letter"


def parse_frontmatter(raw: str) -> Tuple[Dict[str, object], str]:
    if not raw.startswith("---"):
        return {}, raw
    parts = raw.split("---", 2)
    if len(parts) < 3:
        return {}, raw
    fm_text, body = parts[1], parts[2].lstrip("\r\n")
    meta: Dict[str, object] = {}
    current_key = None
    for line in fm_text.splitlines():
        if re.match(r"^\s*-\s+", line) and current_key:
            val = re.sub(r"^\s*-\s+", "", line).strip().strip('"').strip("'")
            meta.setdefault(current_key, [])
            if isinstance(meta[current_key], list):
                meta[current_key].append(val)
            continue
        m = re.match(r"^([A-Za-z0-9_]+):\s*(.*)$", line)
        if m:
            key, val = m.group(1), m.group(2).strip()
            current_key = key
            if val == "":
                meta[key] = []
            else:
                meta[key] = val.strip('"').strip("'")
    return meta, body


def strip_html_tags(s: str) -> str:
    txt = BeautifulSoup(s, "html.parser").get_text(" ", strip=True)
    return " ".join(txt.split())


def format_date_long(date_str: str) -> str:
    try:
        dt = datetime.strptime(date_str[:10], "%Y-%m-%d")
        return dt.strftime("%B %d, %Y").replace(" 0", " ")
    except Exception:
        return date_str


def format_date_short(date_str: str) -> str:
    try:
        dt = datetime.strptime(date_str[:10], "%Y-%m-%d")
        return dt.strftime("%b %d, %Y").replace(" 0", " ")
    except Exception:
        return date_str


def inline_md(text: str) -> str:
    # Preserve inline HTML spans/links while converting markdown emphasis & links
    # Links: [label](url)
    text = re.sub(
        r"\[([^\]]+)\]\(([^)]+)\)",
        lambda m: f'<a href="{html_lib.escape(m.group(2))}" target="_blank" rel="noopener">{m.group(1)}</a>',
        text,
    )
    # Bold **...**
    text = re.sub(r"\*\*([^*]+?)\*\*", r"<strong>\1</strong>", text)
    # Italic *...* (avoid matching inside HTML attributes/tags)
    text = re.sub(r"(?<![<\w*])\*([^*\n]+?)\*(?![*\w])", r"<em>\1</em>", text)
    # Inline code `...`
    text = re.sub(r"`([^`]+?)`", r"<code>\1</code>", text)
    return text


def localize_media_urls(html_text: str) -> str:
    for ext_url, local_rel in EXTERNAL_MEDIA.items():
        if (OUTPUT_DIR / local_rel).exists():
            html_text = html_text.replace(ext_url, "/" + local_rel)
    return html_text


def markdown_to_framer_html(body: str) -> str:
    # Remove VitePress <link ...> and <style>...</style> blocks
    body = re.sub(r"<link[^>]*>", "", body)
    body = re.sub(r"<style[^>]*>.*?</style>", "", body, flags=re.S)
    body = body.replace("<!-- DESC SEP -->", "")
    # Remove outer <div class="libre-baskerville"> wrapper if present
    body = re.sub(r'^\s*<div class="libre-baskerville">\s*', "", body, flags=re.M)
    # Remove duplicate leading H1 heading (# ...) since letter template renders H1 in header
    body = re.sub(r"^\s*#\s+[^\r\n]+\r?\n+", "", body, count=1, flags=re.M)

    lines = body.replace("\r\n", "\n").split("\n")
    out: List[str] = []
    i = 0

    def is_block_start(ln: str) -> bool:
        s = ln.strip()
        return (
            not s
            or s.startswith(("#", ">", "---", "***", "<div", "</div", "<p ", "<p>", "</p>", "<img", "<hr"))
            or bool(re.match(r"^[-*+]\s+", s))
            or bool(re.match(r"^\d+\.\s+", s))
        )

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Raw HTML block (<p align="center">...</p>, <div ...>...</div>, etc.)
        if stripped.startswith("<div") or stripped.startswith("<p ") or stripped.startswith("<p>"):
            block_lines = [line]
            if stripped.startswith("<div") and "</div>" not in stripped:
                i += 1
                while i < len(lines):
                    block_lines.append(lines[i])
                    if "</div>" in lines[i]:
                        break
                    i += 1
            elif (stripped.startswith("<p ") or stripped.startswith("<p>")) and "</p>" not in stripped:
                i += 1
                while i < len(lines):
                    block_lines.append(lines[i])
                    if "</p>" in lines[i]:
                        break
                    i += 1
            raw_block = "\n".join(block_lines)
            # If it's <div class="libre-baskerville-italic">...</div>, convert inner paragraphs nicely
            m_div = re.match(
                r'^\s*<div class="([^"]*)">\s*(.*?)\s*</div>\s*$',
                raw_block,
                flags=re.S,
            )
            if m_div:
                cls_name, inner = m_div.group(1), m_div.group(2).strip()
                if inner:
                    inner_paras = [p.strip() for p in re.split(r"\n\s*\n", inner) if p.strip()]
                    rendered = "".join(
                        f'<p class="framer-text framer-styles-preset-1qjgcj7" dir="auto">{inline_md(p)}</p>'
                        for p in inner_paras
                    )
                    out.append(f'<div class="hidm-callout {cls_name}">{rendered}</div>')
            else:
                out.append(localize_media_urls(raw_block))
            i += 1
            continue

        if stripped == "</div>":
            i += 1
            continue

        # Horizontal rule
        if re.match(r"^(?:---|\*\*\*|___)\s*$", stripped):
            out.append('<hr class="hidm-hr">')
            i += 1
            continue

        # Markdown image ![alt](src)
        m_img = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)\s*$", stripped)
        if m_img:
            alt_t = html_lib.escape(m_img.group(1))
            src_t = localize_media_urls(m_img.group(2).strip())
            out.append(
                f'<figure class="hidm-figure"><img src="{html_lib.escape(src_t)}" alt="{alt_t}"></figure>'
            )
            i += 1
            continue

        # Headings
        m_h = re.match(r"^(#{1,4})\s+(.+)$", stripped)
        if m_h:
            lvl = len(m_h.group(1))
            htxt = inline_md(m_h.group(2).strip())
            if lvl <= 2:
                out.append(f'<h2 class="framer-text framer-styles-preset-1odrtdw" dir="auto">{htxt}</h2>')
            else:
                out.append(f'<h3 class="framer-text framer-styles-preset-wwype0" dir="auto">{htxt}</h3>')
            i += 1
            continue

        # Blockquote
        if stripped.startswith(">"):
            q_lines = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                q_lines.append(re.sub(r"^>\s?", "", lines[i].strip()))
                i += 1
            q_html = "<br>".join(inline_md(ql) for ql in q_lines if ql)
            out.append(f'<blockquote class="hidm-quote" dir="auto"><p>{q_html}</p></blockquote>')
            continue

        # Unordered list
        if re.match(r"^[-*+]\s+", stripped):
            items = []
            while i < len(lines) and re.match(r"^\s*[-*+]\s+", lines[i]):
                item_txt = re.sub(r"^\s*[-*+]\s+", "", lines[i]).strip()
                items.append(f"<li>{inline_md(item_txt)}</li>")
                i += 1
            out.append('<ul class="hidm-list" dir="auto">' + "".join(items) + "</ul>")
            continue

        # Ordered list
        if re.match(r"^\d+\.\s+", stripped):
            items = []
            while i < len(lines) and re.match(r"^\s*\d+\.\s+", lines[i]):
                item_txt = re.sub(r"^\s*\d+\.\s+", "", lines[i]).strip()
                items.append(f"<li>{inline_md(item_txt)}</li>")
                i += 1
            out.append('<ol class="hidm-list" dir="auto">' + "".join(items) + "</ol>")
            continue

        # Paragraph
        p_lines = [stripped]
        i += 1
        while i < len(lines) and not is_block_start(lines[i]):
            p_lines.append(lines[i].strip())
            i += 1
        p_joined = "<br>".join(inline_md(pl) for pl in p_lines) if len(p_lines) > 1 and any(
            len(pl) < 55 for pl in p_lines[:-1]
        ) else " ".join(inline_md(pl) for pl in p_lines)
        out.append(f'<p class="framer-text framer-styles-preset-1qjgcj7" dir="auto">{p_joined}</p>')

    return "\n".join(out)


def load_all_posts() -> List[Dict[str, object]]:
    md_files = sorted(SOURCE_POSTS_DIR.rglob("*.md"))
    posts: List[Dict[str, object]] = []
    used_slugs: set[str] = set()

    for idx, md_path in enumerate(md_files):
        raw = md_path.read_text(encoding="utf-8", errors="replace")
        meta, body = parse_frontmatter(raw)

        title = str(meta.get("title") or md_path.stem).strip()
        date_str = str(meta.get("date") or "2026-01-01").strip()[:10]
        tags = meta.get("tags") if isinstance(meta.get("tags"), list) else []
        category = str(tags[0]) if tags else "Essay"

        # Clean slug derived from filename (or title)
        base_slug = slugify(md_path.stem)
        if base_slug == "bengali":
            base_slug = "architecture-of-intimacy-bengali"
        slug = base_slug
        n = 2
        while slug in used_slugs:
            slug = f"{base_slug}-{n}"
            n += 1
        used_slugs.add(slug)

        # Excerpt
        excerpt_raw = ""
        if "<!-- DESC SEP -->" in body:
            after = body.split("<!-- DESC SEP -->", 1)[1]
            # First paragraph or div after DESC SEP
            m_div = re.search(r'<div class="libre-baskerville-italic">(.*?)</div>', after, re.S)
            if m_div:
                excerpt_raw = strip_html_tags(m_div.group(1))
            else:
                chunks = [c.strip() for c in re.split(r"\n\s*\n", after) if c.strip() and not c.strip().startswith("<p align")]
                if chunks:
                    excerpt_raw = strip_html_tags(chunks[0])
        if not excerpt_raw:
            excerpt_raw = str(meta.get("description") or "").strip()
        if not excerpt_raw:
            excerpt_raw = strip_html_tags(body[:400])
        excerpt_raw = re.sub(r"।(\s*।)+", "।", excerpt_raw).strip()
        if len(excerpt_raw) > 220:
            excerpt_raw = excerpt_raw[:217].rsplit(" ", 1)[0] + "…"

        plain_words = len(strip_html_tags(body).split())
        read_min = max(1, round(plain_words / 200))

        # Prefer post's own image if present, otherwise cycle editorial covers
        cover = COVER_IMAGES[idx % len(COVER_IMAGES)]
        if "/images/men-in-love.jpg" in body:
            cover = "/images/men-in-love.jpg"
        elif "/images/agarsurusesuru.png" in body:
            cover = "/images/agarsurusesuru.png"

        posts.append(
            {
                "title": title,
                "slug": slug,
                "date": date_str,
                "sort_key": str(meta.get("order") or date_str),
                "date_long": format_date_long(date_str),
                "date_short": format_date_short(date_str),
                "tags": tags,
                "category": category,
                "excerpt": excerpt_raw,
                "description": str(meta.get("description") or excerpt_raw),
                "read_min": read_min,
                "word_count": plain_words,
                "lang": detect_post_lang(title + " " + strip_html_tags(body[:1200])),
                "cover": cover,
                "body_html": markdown_to_framer_html(body),
                "source_file": str(md_path.relative_to(SOURCE_BLOG_DOCS)),
            }
        )

    # Sort newest-first (with explicit order timestamp tie-breaker)
    posts.sort(key=lambda p: str(p.get("sort_key") or p["date"]), reverse=True)
    # Re-assign diverse covers cleanly to top 6 so the 3D stack has varied photography
    for i, post in enumerate(posts):
        if post["cover"].startswith("/images/yN6F") or post["cover"].startswith("/images/WmGi") or post["cover"].startswith("/images/eWyj") or post["cover"].startswith("/images/rpV1") or post["cover"].startswith("/images/gh1B") or post["cover"].startswith("/images/IbAZ"):
            post["cover"] = COVER_IMAGES[i % 6]
        post["number"] = f"{i + 1:02d}"
        custom_og = OUTPUT_DIR / "images" / "covers" / f"{post['slug']}.jpg"
        post["og_cover"] = f"/images/covers/{post['slug']}.jpg" if custom_og.is_file() else post["cover"]
    return posts


def copy_base_assets() -> None:
    print("[1/4] Copying fonts, images, and base assets...")
    for folder in ["assets", "fonts", "images"]:
        src = TEMPLATE_DIR / folder
        dst = OUTPUT_DIR / folder
        if src.exists():
            shutil.copytree(src, dst, dirs_exist_ok=True)

    # Copy Heart in Draft Mode public assets (avatar, background, post images)
    if (SOURCE_PUBLIC_DIR / "ava.png").is_file():
        shutil.copy2(SOURCE_PUBLIC_DIR / "ava.png", OUTPUT_DIR / "images" / "ava.png")
    if (SOURCE_PUBLIC_DIR / "bg.jpg").is_file():
        shutil.copy2(SOURCE_PUBLIC_DIR / "bg.jpg", OUTPUT_DIR / "images" / "bg.jpg")
    pub_imgs = SOURCE_PUBLIC_DIR / "images"
    if pub_imgs.is_dir():
        for img in pub_imgs.iterdir():
            if img.is_file():
                shutil.copy2(img, OUTPUT_DIR / "images" / img.name)

    for url, rel in EXTERNAL_MEDIA.items():
        download_optional(url, rel)


def fetch_local_google_fonts_css() -> str:
    """Download Tiro Bangla, Noto Serif Bengali, and Libre Baskerville woff2 fonts locally."""
    fonts_dir = OUTPUT_DIR / "fonts" / "google"
    cached_css = fonts_dir / "fonts.css"
    if cached_css.is_file():
        return cached_css.read_text(encoding="utf-8")

    gf_url = (
        "https://fonts.googleapis.com/css2?"
        "family=Libre+Baskerville:ital,wght@0,400;0,700;1,400&"
        "family=Noto+Serif+Bengali:wght@400;500;600;700&"
        "family=Tiro+Bangla:ital@0;1&display=swap"
    )
    try:
        ctx = ssl.create_default_context()
        req = urllib.request.Request(
            gf_url,
            headers={
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/131.0.0.0 Safari/537.36"
                )
            },
        )
        css_text = urllib.request.urlopen(req, context=ctx, timeout=20).read().decode("utf-8")
        fonts_dir.mkdir(parents=True, exist_ok=True)
        urls = sorted(set(re.findall(r"https://fonts\.gstatic\.com/[^\s)]+\.woff2", css_text)))
        for idx, u in enumerate(urls):
            fname = f"gf_{idx:02d}_{u.rsplit('/', 1)[-1]}"
            dest = fonts_dir / fname
            if not dest.exists():
                f_req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
                dest.write_bytes(urllib.request.urlopen(f_req, context=ctx, timeout=20).read())
            css_text = css_text.replace(u, f"/fonts/google/{fname}")
        cached_css.write_text(css_text, encoding="utf-8")
        print(f"  [FONTS] Cached {len(urls)} local Bengali/Serif woff2 fonts.")
        return css_text
    except Exception as exc:
        print(f"  [WARN] Could not cache Google Fonts locally: {exc}")
        return f"@import url('{gf_url}');"


def write_runtime_assets() -> None:
    fonts_css = fetch_local_google_fonts_css()
    prose_css = fonts_css + """

[data-framer-name="Screen reader label"] {
  position: absolute !important;
  width: 1px !important;
  height: 1px !important;
  padding: 0 !important;
  margin: -1px !important;
  overflow: hidden !important;
  clip: rect(0, 0, 0, 0) !important;
  white-space: nowrap !important;
  border: 0 !important;
  opacity: 0 !important;
  pointer-events: none !important;
}
.framer-hbdjti p,
.framer-hbdjti span {
  font-size: 28px !important;
  line-height: 1.05 !important;
  white-space: normal !important;
}
.framer-kv00uy p,
.framer-kv00uy span {
  font-size: 24px !important;
  line-height: 1.05 !important;
  white-space: nowrap !important;
}
.framer-oa91am span {
  font-size: clamp(32px, 5vw, 56px) !important;
  line-height: 1.05 !important;
}
.framer-1rwigmh h1 {
  line-height: 1.24 !important;
}
/* Apply Tiro Bangla + Noto Serif Bengali cleanly alongside Instrument Serif / Newsreader for all titles & headings */
h1.framer-text,
h2.framer-text,
h3.framer-text,
h4.framer-text,
h1.framer-text span.framer-text,
h2.framer-text span.framer-text,
h3.framer-text span.framer-text,
h4.framer-text span.framer-text,
[data-framer-name="Pinned Item"] p,
[data-framer-name="Pinned Item"] span,
[data-framer-name="Pinned Card"] h2,
[data-framer-name="Archive Row"] h3,
[data-framer-name="Prev Next"] h3 {
  font-family: var(--framer-font-family, "Instrument Serif"), "Tiro Bangla", "Noto Serif Bengali", Georgia, serif !important;
}
[data-framer-name="Archive Row"] h3 {
  line-height: 1.32 !important;
}
[data-framer-name="Pinned Card"] h2 {
  line-height: 1.22 !important;
}
[data-framer-name="Pinned Item"] p,
[data-framer-name="Pinned Item"] span {
  line-height: 1.4 !important;
}
[data-framer-name="Letter Book"] .hidm-book-title {
  font-family: "Instrument Serif", "Tiro Bangla", "Noto Serif Bengali", Georgia, serif !important;
  line-height: 1.3 !important;
  padding: 2px 0;
}
.hidm-body, .framer-1ny3z03 {
  font-family: "Newsreader", "Libre Baskerville", "Tiro Bangla", "Noto Serif Bengali", Georgia, serif;
}
.framer-1ny3z03 p, .framer-1ny3z03 blockquote, .framer-1ny3z03 li,
[data-framer-name="Pinned Card"] p, [data-framer-name="Lede"] h3 {
  font-family: "Newsreader", "Libre Baskerville", "Tiro Bangla", "Noto Serif Bengali", Georgia, serif !important;
  line-height: 1.78;
}
.framer-1ny3z03 h2, .framer-1ny3z03 h3 {
  font-family: "Instrument Serif", "Tiro Bangla", "Noto Serif Bengali", Georgia, serif !important;
  line-height: 1.3 !important;
  margin-top: 28px;
}
.hidm-callout {
  margin: 20px 0;
  padding: 18px 22px;
  border-left: 2px solid var(--token-sOPqJHfMr, #e8501c);
  background: rgba(22, 20, 18, 0.03);
  border-radius: 0 6px 6px 0;
}
.hidm-callout.libre-baskerville-italic p {
  font-style: italic;
}
.hidm-quote {
  margin: 20px 0;
  padding: 4px 0 4px 20px;
  border-left: 2px solid var(--token-sOPqJHfMr, #e8501c);
  color: var(--token-m29CqtcFk, #161412);
  font-style: italic;
}
.hidm-quote p {
  margin: 0;
  font-size: 18px;
  line-height: 1.7;
}
.hidm-list {
  margin: 12px 0 18px;
  padding-left: 22px;
}
.hidm-list li {
  margin: 6px 0;
  font-size: 17px;
  color: var(--token-m29CqtcFk, #161412);
}
.hidm-hr {
  border: 0;
  border-top: 1px solid rgba(22, 20, 18, 0.14);
  margin: 28px 0;
}
.hidm-figure {
  margin: 22px auto;
  text-align: center;
}
.hidm-figure img, .framer-1ny3z03 img {
  max-width: 100%;
  height: auto;
  border-radius: 6px;
}
.hidm-book-inner {
  transition: transform 0.65s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.35s ease;
}
a.framer-nbjh6z:hover .hidm-book-inner {
  transform: translateY(0px) rotateX(-24deg) rotateZ(0deg) translateX(8px) !important;
}
.hidm-reveal {
  transition: opacity 0.6s ease, transform 0.65s cubic-bezier(0.22, 1, 0.36, 1);
}
.hidm-subscribe-status {
  margin-top: 8px;
  font-family: "Inter", sans-serif;
  font-size: 12px;
  color: var(--token-sOPqJHfMr, #e8501c);
}
.hidm-archive-toolbar {
  width: 100%;
  display: flex;
  flex-direction: column;
  gap: 14px;
  padding: 18px 0 20px;
  margin: 4px 0 10px;
  border-top: 1px solid rgba(22, 20, 18, 0.1);
  border-bottom: 1px solid rgba(22, 20, 18, 0.1);
  box-sizing: border-box;
}
.hidm-archive-search {
  width: 100%;
  margin: 0;
  display: flex;
  align-items: center;
  gap: 10px;
  background: rgba(251, 247, 243, 0.85);
  border: 1px solid rgba(22, 20, 18, 0.14);
  border-radius: 999px;
  padding: 9px 16px;
  box-sizing: border-box;
  transition: border-color 0.18s ease, box-shadow 0.18s ease, background 0.18s ease;
}
.hidm-archive-search:focus-within {
  background: #FBF7F3;
  border-color: var(--token-sOPqJHfMr, #e8501c);
  box-shadow: 0 6px 20px -12px rgba(232, 80, 28, 0.35);
}
.hidm-archive-search svg {
  flex: none;
  color: var(--token-HSIX_QD4O, rgba(22, 20, 18, 0.48));
}
.hidm-archive-search input {
  flex: 1;
  min-width: 0;
  background: transparent;
  border: 0;
  outline: none;
  font-family: "Newsreader", "Tiro Bangla", Georgia, serif;
  font-size: 15.5px;
  color: var(--token-m29CqtcFk, #161412);
}
.hidm-archive-search input::placeholder {
  color: var(--token-HSIX_QD4O, rgba(22, 20, 18, 0.48));
}
.hidm-archive-search-count {
  font-family: "Inter", sans-serif;
  font-size: 11px;
  font-weight: 500;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--token-HSIX_QD4O, rgba(22, 20, 18, 0.58));
  white-space: nowrap;
  padding-left: 10px;
  border-left: 1px solid rgba(22, 20, 18, 0.12);
}
[data-framer-name="Letter Stack"] [data-framer-name="Stack"] {
  max-height: 760px !important;
  overflow-y: auto !important;
  overflow-x: hidden !important;
  justify-content: flex-start !important;
  padding: 28px 18px 36px !important;
  box-sizing: border-box !important;
  scroll-behavior: smooth;
}
[data-framer-name="Letter Stack"] [data-framer-name="Stack"]::-webkit-scrollbar {
  width: 10px;
}
[data-framer-name="Letter Stack"] [data-framer-name="Stack"]::-webkit-scrollbar-track {
  background: rgba(251, 247, 243, 0.1);
  border-radius: 999px;
}
[data-framer-name="Letter Stack"] [data-framer-name="Stack"]::-webkit-scrollbar-thumb {
  background: rgba(251, 247, 243, 0.45);
  border-radius: 999px;
  border: 2px solid transparent;
  background-clip: content-box;
}
[data-framer-name="Letter Stack"] [data-framer-name="Stack"]::-webkit-scrollbar-thumb:hover {
  background: var(--token-sOPqJHfMr, #e8501c);
  background-clip: content-box;
}
@media (max-width: 809.98px) {
  [data-framer-name="Letter Stack"] [data-framer-name="Stack"] {
    max-height: 560px !important;
    padding: 20px 8px 28px !important;
  }
  header[data-framer-name="Top Bar"] {
    flex-wrap: wrap !important;
    padding: 12px 18px !important;
    gap: 8px 16px !important;
  }
  header[data-framer-name="Top Bar"] [data-framer-name="Wordmark"] p,
  header[data-framer-name="Top Bar"] [data-framer-name="Wordmark"] span {
    font-size: 23px !important;
    --framer-font-size: 23px !important;
    white-space: nowrap !important;
  }
  header[data-framer-name="Top Bar"] nav[data-framer-name="Navigation"] {
    gap: 14px !important;
    flex-wrap: nowrap !important;
    align-items: center !important;
  }
  header[data-framer-name="Top Bar"] nav[data-framer-name="Navigation"] p,
  header[data-framer-name="Top Bar"] nav[data-framer-name="Navigation"] span,
  header[data-framer-name="Top Bar"] nav[data-framer-name="Navigation"] a {
    font-size: 16px !important;
    --framer-font-size: 16px !important;
    white-space: nowrap !important;
  }
  main [data-framer-name="Top Bar"] {
    flex-wrap: wrap !important;
    justify-content: space-between !important;
    align-items: center !important;
    gap: 8px 14px !important;
    padding: 0 0 12px !important;
  }
  main [data-framer-name="Top Bar"] [data-framer-name="Meta"] {
    flex-wrap: wrap !important;
    gap: 4px 12px !important;
    width: auto !important;
    max-width: 100% !important;
  }
  main [data-framer-name="Top Bar"] p,
  main [data-framer-name="Top Bar"] a {
    font-size: 11px !important;
    letter-spacing: 0.06em !important;
  }
}
@media (max-width: 560px) {
  header[data-framer-name="Top Bar"] nav[data-framer-name="Navigation"] {
    flex: 1 1 100% !important;
    width: 100% !important;
    justify-content: space-between !important;
    gap: 10px !important;
    padding-top: 8px !important;
    border-top: 1px solid rgba(22, 20, 18, 0.08);
  }
  main [data-framer-name="Top Bar"] {
    flex-direction: column !important;
    align-items: flex-start !important;
    gap: 6px !important;
  }
  main [data-framer-name="Top Bar"] [data-framer-name="Meta"] {
    width: 100% !important;
    justify-content: space-between !important;
  }
}
[data-framer-name="Footer"] [data-framer-name="Legal"] {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 12px 24px;
}
.hidm-visitor-counter {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-family: "Inter", sans-serif;
  font-size: 13px;
  line-height: 1.4;
  letter-spacing: -0.01em;
  color: var(--token-HSIX_QD4O, rgba(22, 20, 18, 0.62));
  margin-left: auto;
}
.hidm-vc-dot {
  width: 7px;
  height: 7px;
  border-radius: 999px;
  background: var(--token-sOPqJHfMr, #e8501c);
  flex-shrink: 0;
  box-shadow: 0 0 0 3px rgba(232, 80, 28, 0.16);
}
.hidm-visitor-counter strong {
  color: var(--token-m29CqtcFk, #161412);
  font-weight: 600;
  font-variant-numeric: tabular-nums;
}
@media (max-width: 809.98px) {
  .hidm-visitor-counter {
    margin-left: 0;
  }
}
.hidm-hub-pills {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  width: 100%;
  gap: 7px;
  margin-top: 0;
}
.hidm-hub-pill {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 13px;
  border-radius: 999px;
  border: 1px solid rgba(22, 20, 18, 0.13);
  background: rgba(251, 247, 243, 0.78);
  font-family: "Inter", "Tiro Bangla", sans-serif;
  font-size: 12px;
  font-weight: 500;
  line-height: 1.35;
  color: var(--token-m29CqtcFk, #161412);
  text-decoration: none;
  white-space: nowrap;
  transition: background 0.18s ease, border-color 0.18s ease, color 0.18s ease, transform 0.15s ease;
}
.hidm-hub-pill:hover,
.hidm-hub-pill.is-active {
  background: var(--token-sOPqJHfMr, #e8501c);
  border-color: var(--token-sOPqJHfMr, #e8501c);
  color: #FBF7F3;
}
.hidm-hub-pill:hover {
  transform: translateY(-1px);
}
.hidm-post-topics {
  margin-top: 32px;
  padding-top: 20px;
  border-top: 1px solid rgba(22, 20, 18, 0.12);
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
}
.hidm-post-topics-label {
  font-family: "Inter", sans-serif;
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--token-HSIX_QD4O, rgba(22, 20, 18, 0.58));
  margin-right: 4px;
}
.hidm-hub-shell {
  width: 100%;
  margin-top: 28px;
}
/* Top editorial reading rail (GSAP ScrollTrigger scrubbed) */
.hidm-scroll-rail {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 2px;
  background: linear-gradient(90deg, var(--token-sOPqJHfMr, #e8501c) 0%, #c83d11 100%);
  transform-origin: left center;
  transform: scaleX(0);
  z-index: 9999;
  pointer-events: none;
  will-change: transform;
}

/* Cue 3D Book Carousel Reading Mode + Framer Vitrine & GSAP Polish */
.bc-stage {
  position: relative;
  width: 100%;
  height: 575px;
  border-radius: 12px;
  border: 1px solid rgba(22, 20, 18, 0.13);
  background:
    radial-gradient(ellipse at 50% 45%, rgba(251, 247, 243, 0.97) 0%, rgba(241, 233, 223, 0.88) 70%, rgba(229, 218, 205, 0.94) 100%);
  box-shadow:
    inset 0 1px 0 rgba(255, 255, 255, 0.72),
    0 24px 56px -34px rgba(22, 20, 18, 0.3);
  overflow: hidden;
  user-select: none;
  touch-action: pan-y;
  --mx: 50%;
  --my: 45%;
  --bc-glow: rgba(25, 32, 65, 0.16);
}
.bc-ambient-orb {
  position: absolute;
  left: 50%;
  top: 48%;
  width: 520px;
  height: 420px;
  transform: translate(-50%, -50%);
  border-radius: 50%;
  background: radial-gradient(circle, var(--bc-glow) 0%, transparent 68%);
  filter: blur(36px);
  pointer-events: none;
  z-index: 1;
}
.bc-spotlight {
  position: absolute;
  inset: 0;
  background: radial-gradient(460px circle at var(--mx) var(--my), rgba(255, 255, 255, 0.42), transparent 65%);
  pointer-events: none;
  z-index: 2;
  opacity: 0;
  transition: opacity 0.35s ease;
}
.bc-stage:hover .bc-spotlight {
  opacity: 1;
}
.bc-floor-shadow {
  position: absolute;
  left: 50%;
  bottom: 54px;
  width: 440px;
  max-width: 78%;
  height: 26px;
  transform: translateX(-50%);
  background: radial-gradient(ellipse at center, rgba(22, 20, 18, 0.22) 0%, rgba(22, 20, 18, 0.06) 52%, transparent 75%);
  filter: blur(6px);
  pointer-events: none;
  z-index: 3;
}
.bc-stage::after {
  content: "";
  position: absolute;
  left: 8%;
  right: 8%;
  bottom: 62px;
  height: 1px;
  background: linear-gradient(90deg, transparent 0%, rgba(22, 20, 18, 0.15) 22%, rgba(22, 20, 18, 0.15) 78%, transparent 100%);
  pointer-events: none;
  z-index: 3;
}
.bc-tl, .bc-tr {
  position: absolute;
  top: 24px;
  z-index: 15;
  opacity: 0.78;
  font-family: "Inter", sans-serif;
  color: var(--token-m29CqtcFk, #161412);
}
.bc-tl {
  left: 28px;
  font-family: "Instrument Serif", Georgia, serif;
  font-size: 20px;
  letter-spacing: -0.01em;
}
.bc-tr {
  right: 28px;
  font-size: 10.5px;
  font-weight: 600;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  transition: opacity 0.25s ease;
}
.bc-stage[data-reading="true"] .bc-tr {
  opacity: 0;
  pointer-events: none;
}
.bc-header {
  position: absolute;
  top: 56px;
  left: 0;
  width: 100%;
  text-align: center;
  z-index: 12;
  pointer-events: none;
  padding: 0 24px;
  box-sizing: border-box;
  transition: opacity 0.45s ease, transform 0.45s ease;
}
.bc-header.hidden {
  opacity: 0;
  transform: translateY(-10px);
}
.bc-title {
  font-family: "Inter", "Tiro Bangla", sans-serif;
  font-size: 12.5px;
  font-weight: 500;
  text-transform: uppercase;
  letter-spacing: 2.6px;
  margin: 0;
  color: var(--token-m29CqtcFk, #161412);
}
.bc-hint {
  margin: 6px 0 0;
  font-family: "Newsreader", Georgia, serif;
  font-style: italic;
  font-size: 13px;
  color: var(--token-HSIX_QD4O, rgba(22, 20, 18, 0.56));
}
.bc-close {
  position: absolute;
  top: 20px;
  right: 24px;
  width: 42px;
  height: 42px;
  border: 1px solid rgba(22, 20, 18, 0.16);
  border-radius: 999px;
  background: rgba(251, 247, 243, 0.9);
  cursor: pointer;
  z-index: 120;
  opacity: 0;
  pointer-events: none;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: opacity 0.35s ease, transform 0.35s ease, border-color 0.3s ease;
}
.bc-close:hover {
  transform: scale(1.08);
  border-color: var(--token-sOPqJHfMr, #e8501c);
}
.bc-close.visible {
  opacity: 1;
  pointer-events: auto;
}
.bc-close-wrap {
  position: relative;
  width: 14px;
  height: 14px;
}
.bc-line {
  position: absolute;
  top: 50%;
  left: 0;
  width: 100%;
  height: 1px;
  background: #161412;
  transition: transform 0.4s cubic-bezier(0.16, 1, 0.3, 1);
}
.bc-close.visible .bc-line-1 { transform: translateY(-50%) rotate(45deg); }
.bc-close.visible .bc-line-2 { transform: translateY(-50%) rotate(-45deg); }
.bc-close:hover .bc-line-1 { transform: translateY(-50%) rotate(135deg); }
.bc-close:hover .bc-line-2 { transform: translateY(-50%) rotate(45deg); }

.bc-scene {
  position: absolute;
  inset: 0;
  z-index: 5;
  perspective: 3000px;
  overflow: hidden;
  cursor: grab;
}
.bc-scene:active {
  cursor: grabbing;
}
.bc-track {
  position: absolute;
  bottom: 66px;
  left: 50%;
  transform-style: preserve-3d;
  will-change: transform;
}
.bc-wrapper {
  position: absolute;
  bottom: 0;
  transform-style: preserve-3d;
  will-change: transform;
  cursor: pointer;
}
.bc-book {
  position: relative;
  width: 230px;
  transform-style: preserve-3d;
  transform-origin: left center;
}
.bc-face {
  position: absolute;
  backface-visibility: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
}
.bc-hinge {
  position: absolute;
  width: 230px;
  height: 100%;
  top: 0;
  left: 0;
  transform-origin: left center;
  transform-style: preserve-3d;
  will-change: transform;
}
.bc-front {
  width: 100%;
  height: 100%;
  top: 0;
  left: 0;
  border-radius: 2px 6px 6px 2px;
  flex-direction: column;
  justify-content: space-between;
  align-items: flex-start;
  padding: 24px 20px 22px 26px;
  box-sizing: border-box;
  box-shadow:
    inset 12px 0 18px -10px rgba(0, 0, 0, 0.52),
    inset 2px 0 0 rgba(255, 255, 255, 0.16),
    0 16px 32px -18px rgba(16, 12, 10, 0.5);
}
.bc-front::before {
  content: "";
  position: absolute;
  top: 0;
  bottom: 0;
  left: 11px;
  width: 1px;
  background: rgba(255, 255, 255, 0.18);
  box-shadow: 1px 0 0 rgba(0, 0, 0, 0.28);
  pointer-events: none;
  z-index: 3;
}
.bc-front.has-cover-img {
  padding: 0;
}
.bc-cover-img {
  position: relative;
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
  user-select: none;
  -webkit-user-drag: none;
}
.bc-inside {
  width: 100%;
  height: 100%;
  top: 0;
  left: 0;
  background: #F3ECE2;
  transform: rotateY(180deg) translateZ(1px);
  background-image: linear-gradient(to left, rgba(22, 20, 18, 0.16) 0%, rgba(22, 20, 18, 0) 14%);
  padding: 26px 22px;
  box-sizing: border-box;
  flex-direction: column;
  justify-content: center;
  text-align: center;
  border-radius: 6px 2px 2px 6px;
}
.bc-inside-quote {
  font-family: "Newsreader", "Tiro Bangla", Georgia, serif;
  font-style: italic;
  font-size: 13px;
  line-height: 1.6;
  color: rgba(22, 20, 18, 0.72);
  margin: 0;
}
.bc-inside-mark {
  margin-top: 16px;
  font-family: "Inter", sans-serif;
  font-size: 9.5px;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  color: rgba(22, 20, 18, 0.45);
}
.bc-page {
  width: 226px;
  height: calc(100% - 4px);
  top: 2px;
  left: 2px;
  background: #FCF9F5;
  box-sizing: border-box;
  box-shadow: inset 8px 0 16px -8px rgba(22, 20, 18, 0.16), inset -4px 0 10px rgba(0, 0, 0, 0.03);
  border-radius: 1px 4px 4px 1px;
  align-items: stretch;
  justify-content: stretch;
}
.bc-page-inner {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  text-align: left;
  padding: 22px 18px 18px 20px;
  width: 100%;
  box-sizing: border-box;
}
.bc-page-eyebrow {
  font-family: "Inter", sans-serif;
  font-size: 9.5px;
  font-weight: 600;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  color: var(--token-sOPqJHfMr, #e8501c);
  margin-bottom: 6px;
}
.bc-page-title {
  font-family: "Instrument Serif", "Tiro Bangla", Georgia, serif;
  font-size: 20px;
  font-weight: 400;
  line-height: 1.18;
  color: #161412;
  margin: 0;
}
.bc-page-rule {
  width: 24px;
  height: 1px;
  background: rgba(22, 20, 18, 0.28);
  margin: 10px 0;
}
.bc-page-blurb {
  font-family: "Newsreader", "Tiro Bangla", Georgia, serif;
  font-size: 12.5px;
  line-height: 1.48;
  color: rgba(22, 20, 18, 0.76);
  margin: 0;
}
.bc-page-links {
  display: flex;
  flex-direction: column;
  gap: 6px;
  margin-top: 12px;
}
.bc-page-link {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 7px 11px;
  border-radius: 999px;
  border: 1px solid rgba(22, 20, 18, 0.16);
  font-family: "Inter", sans-serif;
  font-size: 11px;
  font-weight: 500;
  color: #161412;
  text-decoration: none;
  background: #FBF7F3;
  transition: background 0.18s ease, border-color 0.18s ease, color 0.18s ease;
}
.bc-page-link.is-primary {
  background: #161412;
  border-color: #161412;
  color: #FBF7F3;
}
.bc-page-link:hover {
  background: var(--token-sOPqJHfMr, #e8501c);
  border-color: var(--token-sOPqJHfMr, #e8501c);
  color: #FBF7F3;
}
.bc-overlay {
  position: absolute;
  inset: 0;
  pointer-events: none;
  background: linear-gradient(to right, rgba(255, 255, 255, 0.18) 0%, rgba(255, 255, 255, 0) 12%, rgba(0, 0, 0, 0.08) 94%, rgba(0, 0, 0, 0.22) 100%);
}
.bc-front-vol {
  position: relative;
  font-family: "Inter", sans-serif;
  font-size: 10px;
  font-weight: 600;
  letter-spacing: 0.16em;
  text-transform: uppercase;
}
.bc-front-mid {
  position: relative;
}
.bc-front-title {
  font-family: "Instrument Serif", "Tiro Bangla", Georgia, serif;
  font-size: 27px;
  line-height: 1.1;
  white-space: pre-line;
}
.bc-front-sub {
  margin-top: 8px;
  font-family: "Newsreader", "Tiro Bangla", Georgia, serif;
  font-style: italic;
  font-size: 13px;
  line-height: 1.35;
  opacity: 0.85;
}
.bc-front-author {
  position: relative;
  width: 100%;
  padding-top: 10px;
  border-top: 1px solid rgba(255, 255, 255, 0.22);
  font-family: "Inter", sans-serif;
  font-size: 10px;
  font-weight: 500;
  letter-spacing: 0.14em;
  text-transform: uppercase;
}
.bc-back {
  width: 230px;
  height: 100%;
  top: 0;
  left: 0;
}
.bc-spine {
  width: 44px;
  height: 100%;
  top: 0;
  left: -22px;
  transform: rotateY(-90deg);
  box-shadow: inset 5px 0 10px rgba(255, 255, 255, 0.18), inset -5px 0 10px rgba(0, 0, 0, 0.35);
  border-right: 1px solid rgba(0, 0, 0, 0.12);
}
.bc-spine-text {
  writing-mode: vertical-rl;
  text-orientation: mixed;
  transform: rotate(180deg);
  font-family: "Inter", "Tiro Bangla", sans-serif;
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 1.2px;
  text-transform: uppercase;
  white-space: nowrap;
  padding: 16px 0;
  max-height: 92%;
  overflow: hidden;
  text-overflow: ellipsis;
}
.bc-pages {
  background: #f4efe8;
  background-image: repeating-linear-gradient(to right, transparent, transparent 2px, rgba(0, 0, 0, 0.05) 2px, rgba(0, 0, 0, 0.05) 3px);
}
.bc-pages-right { width: 44px; height: 100%; top: 0; left: 208px; transform: rotateY(90deg); }
.bc-pages-top {
  width: 230px;
  height: 44px;
  left: 0;
  top: -22px;
  transform: rotateX(90deg);
  background-image: repeating-linear-gradient(to bottom, transparent, transparent 2px, rgba(0, 0, 0, 0.05) 2px, rgba(0, 0, 0, 0.05) 3px);
}
.bc-pages-bottom {
  width: 230px;
  height: 44px;
  left: 0;
  bottom: -22px;
  transform: rotateX(-90deg);
  background-image: repeating-linear-gradient(to bottom, transparent, transparent 2px, rgba(0, 0, 0, 0.05) 2px, rgba(0, 0, 0, 0.05) 3px);
  box-shadow: 0 0 18px 4px rgba(22, 20, 18, 0.16);
}
.bc-controls {
  position: absolute;
  bottom: 18px;
  left: 50%;
  transform: translateX(-50%);
  display: flex;
  align-items: center;
  gap: 12px;
  z-index: 25;
}
.bc-nav-btn {
  width: 28px;
  height: 28px;
  border-radius: 999px;
  border: 1px solid rgba(22, 20, 18, 0.16);
  background: rgba(251, 247, 243, 0.88);
  color: #161412;
  display: grid;
  place-items: center;
  cursor: pointer;
  font-size: 13px;
  line-height: 1;
  transition: background 0.18s ease, border-color 0.18s ease, color 0.18s ease;
}
.bc-nav-btn:hover {
  background: var(--token-sOPqJHfMr, #e8501c);
  border-color: var(--token-sOPqJHfMr, #e8501c);
  color: #FBF7F3;
}
.bc-progress {
  width: 160px;
  height: 2px;
  background: rgba(22, 20, 18, 0.14);
  border-radius: 999px;
  overflow: hidden;
}
.bc-progress-bar {
  height: 100%;
  width: 0%;
  background: var(--token-m29CqtcFk, #161412);
  will-change: width;
}
@media (max-width: 720px) {
  .bc-stage { height: 500px; }
  .bc-tl, .bc-tr { display: none; }
  .bc-scene { perspective: 2000px; }
}
@media (prefers-reduced-motion: reduce) {
  .bc-book, .bc-hinge, .bc-header, .bc-close, .bc-line { transition: none !important; }
}

.hidm-books-section {
  width: 100%;
  max-width: 1120px;
  padding: 56px 56px 72px;
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
  gap: 24px;
  border-top: 1px solid rgba(22, 20, 18, 0.1);
}
@media (max-width: 1199.98px) {
  .hidm-books-section {
    padding: 52px 32px 64px;
  }
}
@media (max-width: 809.98px) {
  .hidm-books-section {
    padding: 40px 20px 56px;
  }
}
.hidm-books-header {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-end;
  justify-content: space-between;
  gap: 12px 24px;
  padding-bottom: 16px;
  border-bottom: 1px solid rgba(22, 20, 18, 0.12);
}
.hidm-books-eyebrow {
  font-family: "Inter", sans-serif;
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: var(--token-sOPqJHfMr, #e8501c);
  margin: 0 0 6px;
}
.hidm-books-heading {
  font-family: "Instrument Serif", "Tiro Bangla", Georgia, serif;
  font-size: clamp(38px, 4.5vw, 54px);
  line-height: 1.04;
  letter-spacing: -0.025em;
  font-weight: 400;
  color: var(--token-m29CqtcFk, #161412);
  margin: 0;
}
.hidm-books-sub {
  font-family: "Inter", sans-serif;
  font-size: 11.5px;
  letter-spacing: 0.11em;
  text-transform: uppercase;
  color: var(--token-HSIX_QD4O, rgba(22, 20, 18, 0.58));
  text-decoration: none;
  white-space: nowrap;
  padding-bottom: 4px;
  border-bottom: 1px solid transparent;
  transition: color 0.18s ease, border-color 0.18s ease;
}
.hidm-books-sub:hover {
  color: var(--token-sOPqJHfMr, #e8501c);
  border-color: var(--token-sOPqJHfMr, #e8501c);
}
.hidm-books-index {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 18px;
  width: 100%;
}
@media (max-width: 1060px) {
  .hidm-books-index {
    grid-template-columns: 1fr;
  }
}
.hidm-book-card {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  background: rgba(251, 247, 243, 0.9);
  border: 1px solid rgba(22, 20, 18, 0.12);
  border-radius: 8px;
  padding: 18px 20px;
  box-sizing: border-box;
  cursor: pointer;
  transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
}
.hidm-book-card:hover,
.hidm-book-card.is-selected {
  transform: translateY(-2px);
  border-color: rgba(232, 80, 28, 0.52);
  box-shadow: 0 14px 28px -20px rgba(22, 20, 18, 0.26);
}
.hidm-book-head {
  display: flex;
  align-items: flex-start;
  gap: 14px;
  margin-bottom: 10px;
}
.hidm-book-thumb {
  width: 52px;
  height: 76px;
  border-radius: 3px;
  object-fit: cover;
  flex: none;
  box-shadow: 0 6px 14px -8px rgba(22, 20, 18, 0.45);
  border: 1px solid rgba(22, 20, 18, 0.1);
}
.hidm-book-meta {
  font-family: "Inter", sans-serif;
  font-size: 10.5px;
  font-weight: 600;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: var(--token-sOPqJHfMr, #e8501c);
  margin: 0 0 6px;
}
.hidm-book-title {
  font-family: "Instrument Serif", "Tiro Bangla", Georgia, serif;
  font-size: 23px;
  line-height: 1.24;
  font-weight: 400;
  color: var(--token-m29CqtcFk, #161412);
  margin: 0 0 8px;
}
.hidm-book-blurb {
  font-family: "Newsreader", "Tiro Bangla", Georgia, serif;
  font-size: 14px;
  line-height: 1.5;
  color: var(--token-HSIX_QD4O, rgba(22, 20, 18, 0.72));
  margin: 0 0 14px;
}
.hidm-book-links {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: auto;
  padding-top: 12px;
  border-top: 1px solid rgba(22, 20, 18, 0.1);
}
.hidm-book-link {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 6px 13px;
  border-radius: 999px;
  font-family: "Inter", sans-serif;
  font-size: 11.5px;
  font-weight: 500;
  text-decoration: none;
  border: 1px solid rgba(22, 20, 18, 0.18);
  color: var(--token-m29CqtcFk, #161412);
  background: transparent;
  transition: background 0.18s ease, border-color 0.18s ease, color 0.18s ease;
}
.hidm-book-link.is-primary {
  background: var(--token-m29CqtcFk, #161412);
  border-color: var(--token-m29CqtcFk, #161412);
  color: #FBF7F3;
}
.hidm-book-link:hover {
  background: var(--token-sOPqJHfMr, #e8501c);
  border-color: var(--token-sOPqJHfMr, #e8501c);
  color: #FBF7F3;
}
.hidm-hub-intro {
  font-family: "Newsreader", "Tiro Bangla", "Noto Serif Bengali", Georgia, serif;
  font-size: 18px;
  line-height: 1.75;
  color: var(--token-m29CqtcFk, #161412);
  max-width: 720px;
  margin: 0 0 20px;
}
.hidm-hub-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 22px;
  margin-top: 24px;
}
.hidm-hub-card {
  display: flex;
  flex-direction: column;
  text-decoration: none;
  background: rgba(251, 247, 243, 0.9);
  border: 1px solid rgba(22, 20, 18, 0.12);
  border-radius: 6px;
  overflow: hidden;
  transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
}
.hidm-hub-card:hover {
  transform: translateY(-2px);
  border-color: var(--token-sOPqJHfMr, #e8501c);
  box-shadow: 0 12px 28px -18px rgba(22, 20, 18, 0.25);
}
.hidm-hub-card img {
  width: 100%;
  height: auto;
  aspect-ratio: 1200 / 630;
  object-fit: cover;
  display: block;
}
.hidm-hub-card-body {
  padding: 16px 18px 18px;
  display: flex;
  flex-direction: column;
  gap: 8px;
  flex: 1;
}
.hidm-hub-card-meta {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 2px 6px;
  font-family: "Inter", sans-serif;
  font-size: 11px;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--token-HSIX_QD4O, rgba(22, 20, 18, 0.58));
}
.hidm-hub-card-title {
  margin: 0;
  font-family: "Instrument Serif", "Tiro Bangla", "Noto Serif Bengali", Georgia, serif;
  font-size: 23px;
  line-height: 1.3;
  font-weight: 400;
  color: var(--token-m29CqtcFk, #161412);
}
.hidm-hub-card-desc {
  margin: 0;
  font-family: "Newsreader", "Tiro Bangla", "Noto Serif Bengali", Georgia, serif;
  font-size: 14.5px;
  line-height: 1.55;
  color: var(--token-HSIX_QD4O, rgba(22, 20, 18, 0.72));
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
.hidm-series-box {
  margin-top: 32px;
  padding: 20px 22px;
  border-radius: 6px;
  background: #F6EFE6;
  border: 1px solid rgba(22, 20, 18, 0.14);
}
.hidm-series-kicker {
  font-family: "Inter", "Tiro Bangla", sans-serif;
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: var(--token-sOPqJHfMr, #e8501c);
  margin-bottom: 6px;
}
.hidm-series-title {
  font-family: "Instrument Serif", "Tiro Bangla", Georgia, serif;
  font-size: 22px;
  line-height: 1.3;
  letter-spacing: normal;
  color: var(--token-m29CqtcFk, #161412);
  margin: 0 0 12px;
}
.hidm-series-links {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
.hidm-story-faq {
  margin-top: 24px;
  padding: 18px 20px;
  border-radius: 6px;
  background: rgba(239, 230, 218, 0.52);
  border: 1px solid rgba(22, 20, 18, 0.12);
}
.hidm-story-faq-title {
  font-family: "Inter", "Tiro Bangla", sans-serif;
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: var(--token-HSIX_QD4O, rgba(22, 20, 18, 0.65));
  margin: 0 0 8px;
}
[data-framer-name="Body"] .hidm-story-faq > p {
  font-family: "Newsreader", "Tiro Bangla", Georgia, serif !important;
  font-size: 15px !important;
  line-height: 1.65 !important;
  color: var(--token-HSIX_QD4O, rgba(22, 20, 18, 0.78)) !important;
  margin: 0 0 12px !important;
}
.hidm-story-faq details {
  border-top: 1px solid rgba(22, 20, 18, 0.1);
  padding: 10px 0;
}
.hidm-story-faq summary {
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  font-family: "Newsreader", "Tiro Bangla", Georgia, serif;
  font-size: 15.5px;
  font-weight: 600;
  line-height: 1.45;
  color: var(--token-m29CqtcFk, #161412);
  list-style: none;
}
.hidm-story-faq summary::-webkit-details-marker {
  display: none;
}
.hidm-story-faq summary::after {
  content: "+";
  font-family: "Inter", sans-serif;
  font-size: 16px;
  font-weight: 400;
  color: var(--token-sOPqJHfMr, #e8501c);
  flex-shrink: 0;
}
.hidm-story-faq details[open] summary::after {
  content: "−";
}
[data-framer-name="Body"] .hidm-story-faq details p {
  margin: 8px 0 2px !important;
  font-size: 14.5px !important;
  line-height: 1.6 !important;
  color: var(--token-HSIX_QD4O, rgba(22, 20, 18, 0.75)) !important;
}
.hidm-related-section {
  margin-top: 32px;
  padding-top: 24px;
  border-top: 1px solid rgba(22, 20, 18, 0.12);
}
[data-framer-name="Body"] .hidm-related-heading {
  font-family: "Instrument Serif", "Tiro Bangla", "Noto Serif Bengali", Georgia, serif !important;
  font-size: 26px !important;
  line-height: 1.3 !important;
  letter-spacing: normal !important;
  font-weight: 400 !important;
  color: var(--token-m29CqtcFk, #161412) !important;
  margin: 0 0 16px !important;
}
.hidm-related-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 18px;
}
@media (max-width: 720px) {
  .hidm-related-grid {
    grid-template-columns: 1fr;
  }
}
.rmc-card {
  position: relative;
  flex: none;
  width: 100%;
  height: 436px;
  max-width: 100%;
  overflow: hidden;
  overflow: clip;
  border-radius: 22px;
  contain: layout paint;
  isolation: isolate;
  background: #FBF7F3;
  font-family: "Inter", "Noto Sans Bengali", system-ui, sans-serif;
  -webkit-tap-highlight-color: transparent;
  outline: none;
  box-shadow: 0 24px 52px -22px rgba(22, 20, 18, 0.34), 0 0 0 1px rgba(22, 20, 18, 0.08);
}
.rmc-card *, .rmc-card *::before, .rmc-card *::after {
  box-sizing: border-box;
}
.rmc-card img.rmc-slide,
.framer-1ny3z03 .rmc-card img.rmc-slide {
  max-width: none !important;
  width: 100% !important;
  height: 100% !important;
  border-radius: 0 !important;
  margin: 0 !important;
  padding: 0 !important;
}
.rmc-card:focus-visible {
  box-shadow: 0 24px 52px -22px rgba(22, 20, 18, 0.38), 0 0 0 2px #e8501c;
}
.rmc-ghost {
  position: absolute;
  inset: 0;
  visibility: hidden;
  pointer-events: none;
  display: flex;
  flex-direction: column;
}
.rmc-ghost-a {
  padding: 20px 18px 20px;
  container-type: inline-size;
}
.rmc-ghost-a .rmc-head {
  display: flex;
  align-items: center;
  gap: 12px;
}
.rmc-ghost-a .rmc-headtxt {
  flex: 1;
  min-width: 0;
}
.rmc-ghost-a .rmc-gstats {
  margin-top: auto;
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
}
.rmc-ghost-a .rmc-gstat {
  padding: 0 6px 0 10px;
}
.rmc-ghost-a .rmc-gstat:first-child {
  padding-left: 0;
}
.rmc-ghost-b {
  padding: 7px;
  container-type: inline-size;
}
.rmc-ghost-b .rmc-gframe {
  flex: 1 1 auto;
  min-height: 96px;
}
.rmc-ghost-b .rmc-body {
  flex: none;
  padding: 14px 10px 8px 10px;
}
.rmc-ghost-b .rmc-foot {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px 14px;
  margin-top: 12px;
}
.rmc-ghost-b .rmc-gstats {
  display: flex;
  gap: 14px;
}
.rmc-ghost-b .rmc-gbtn {
  margin-left: auto;
}
.rmc-t {
  display: block;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  font-family: "Instrument Serif", "Tiro Bangla", "Noto Serif Bengali", Georgia, serif;
  font-weight: 400;
  letter-spacing: -0.015em;
  line-height: 1.28;
  padding: 1px 0;
}
.rmc-a {
  display: block;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  font-size: 12.5px;
  line-height: 1.35;
  margin-top: 2px;
}
.rmc-ghost-b .rmc-a {
  margin-top: 3px;
}
.rmc-card p.rmc-syn,
.framer-1ny3z03 .rmc-card p.rmc-syn {
  display: -webkit-box !important;
  -webkit-box-orient: vertical !important;
  -webkit-line-clamp: 3 !important;
  overflow: hidden !important;
  font-family: "Newsreader", "Tiro Bangla", "Noto Serif Bengali", Georgia, serif !important;
  font-size: 13px !important;
  line-height: 1.48 !important;
  margin: 10px 0 0 !important;
  color: #5b5752 !important;
  font-weight: 400 !important;
}
.rmc-card p.rmc-live.rmc-syn,
.framer-1ny3z03 .rmc-card p.rmc-live.rmc-syn {
  margin: 0 !important;
}
.rmc-gs {
  display: inline-block;
  vertical-align: top;
}
.rmc-sv {
  display: block;
  font-size: 15px;
  font-weight: 500;
  line-height: 1.2;
  letter-spacing: -0.01em;
  white-space: nowrap;
}
.rmc-sl {
  display: block;
  font-size: 11px;
  line-height: 1.3;
  margin-top: 2px;
  white-space: nowrap;
}
.rmc-gbtn {
  flex: none;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border-radius: 999px;
  font-size: 12.5px;
  font-weight: 500;
  line-height: 1;
  white-space: nowrap;
}
.rmc-ghost-a .rmc-gbtn {
  height: 34px;
  padding: 0 16px;
}
.rmc-ghost-b .rmc-gbtn {
  height: 38px;
  padding: 0 18px;
}
.rmc-live {
  position: absolute;
  left: 0;
  top: 0;
  will-change: transform;
}
.rmc-ink > span {
  display: block;
}
.rmc-ink > .rmc-inkd {
  position: absolute;
  left: 0;
  top: 0;
  width: 100%;
}
.rmc-inkl .rmc-t, .rmc-inkl .rmc-sv {
  color: #FBF7F3;
}
.rmc-inkd .rmc-t, .rmc-inkd .rmc-sv {
  color: #161412;
}
.rmc-inkl .rmc-a {
  color: rgba(251, 247, 243, 0.74);
}
.rmc-inkd .rmc-a {
  color: #2d2926;
}
.rmc-inkl .rmc-sl {
  color: rgba(251, 247, 243, 0.66);
}
.rmc-inkd .rmc-sl {
  color: #6a635c;
}
.rmc-div {
  background: rgba(251, 247, 243, 0.28);
}
.rmc-frame {
  position: absolute;
  left: 0;
  top: 0;
  overflow: hidden;
  overflow: clip;
  background: #1a1816;
  z-index: 0;
}
.rmc-slide {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
  object-position: 50% 52%;
  display: block;
  user-select: none;
  -webkit-user-drag: none;
}
.rmc-scrim {
  position: absolute;
  inset: 0;
  pointer-events: none;
  background: linear-gradient(180deg, rgba(16, 14, 12, 0.76) 0%, rgba(16, 14, 12, 0.22) 38%, rgba(16, 14, 12, 0.16) 56%, rgba(14, 12, 10, 0.84) 100%);
}
.rmc-ctl {
  position: absolute;
  inset: 0;
  pointer-events: none;
}
.rmc-arrow {
  position: absolute;
  top: 50%;
  width: 28px;
  height: 28px;
  margin-top: -14px;
  border-radius: 999px;
  border: 1px solid rgba(255, 255, 255, 0.34);
  background: rgba(22, 20, 18, 0.32);
  -webkit-backdrop-filter: blur(8px);
  backdrop-filter: blur(8px);
  color: #fff;
  display: grid;
  place-items: center;
  cursor: pointer;
  padding: 0;
  transition: background-color 0.2s;
}
.rmc-arrow:hover {
  background: rgba(22, 20, 18, 0.56);
}
.rmc-arrow svg {
  width: 13px;
  height: 13px;
  display: block;
}
.rmc-dots {
  position: absolute;
  left: 50%;
  bottom: 8px;
  transform: translateX(-50%);
  display: flex;
  gap: 2px;
}
.rmc-dot {
  width: 16px;
  height: 16px;
  padding: 0;
  border: 0;
  background: none;
  cursor: pointer;
  display: grid;
  place-items: center;
}
.rmc-dot::before {
  content: '';
  width: 6px;
  height: 6px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.45);
  transition: background-color 0.3s;
}
.rmc-dot[aria-current="true"]::before {
  background: #fff;
}
.rmc-btn {
  position: absolute;
  left: 0;
  top: 0;
  border: 0;
  padding: 0;
  border-radius: 999px;
  cursor: pointer;
  font: inherit;
  font-size: 12.5px;
  font-weight: 500;
  line-height: 1;
  white-space: nowrap;
  display: grid;
  place-items: center;
  overflow: hidden;
  background: none;
  text-decoration: none !important;
  z-index: 3;
}
.rmc-btn > .rmc-glass {
  position: absolute;
  inset: 0;
  border-radius: inherit;
  background: rgba(255, 255, 255, 0.16);
  box-shadow: inset 0 0 0 1px rgba(255, 255, 255, 0.36), inset 0 1px 0 rgba(255, 255, 255, 0.32);
  -webkit-backdrop-filter: blur(12px) saturate(1.2);
  backdrop-filter: blur(12px) saturate(1.2);
}
.rmc-btn > .rmc-solid {
  position: absolute;
  inset: 0;
  border-radius: inherit;
  background: linear-gradient(180deg, #f6f6f5 0%, #dedede 100%);
  box-shadow: inset 0 1px 0 #fff, inset 0 0 0 1px rgba(0, 0, 0, 0.08);
}
.rmc-btn > .rmc-bl {
  position: absolute;
  inset: 0;
  display: grid;
  place-items: center;
}
.rmc-btn > .rmc-bl-l {
  color: #FBF7F3;
}
.rmc-btn > .rmc-bl-d {
  color: #161412;
}
.rmc-btn:focus-visible, .rmc-arrow:focus-visible, .rmc-dot:focus-visible {
  outline: 2px solid #e8501c;
  outline-offset: 2px;
}
.rmc-btnshadow {
  position: absolute;
  left: 0;
  top: 0;
  border-radius: 999px;
  pointer-events: none;
  box-shadow: 0 10px 22px -8px rgba(0, 0, 0, 0.35);
  z-index: 2;
}
@container (max-width: 340px) {
  .rmc-ghost-a .rmc-gstats {
    grid-template-columns: repeat(4, auto);
    justify-content: space-between;
  }
  .rmc-ghost-a .rmc-gstat {
    padding: 0 0 0 8px;
  }
}
@container (max-width: 380px) {
  .rmc-ghost-b .rmc-gbtn {
    flex: 1 1 100%;
    margin-left: 0;
  }
}
.hidm-share-bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px 10px;
  margin-top: 40px;
  padding-top: 22px;
  border-top: 1px solid rgba(22, 20, 18, 0.14);
}
.hidm-share-label {
  font-family: "Inter", "Noto Sans Bengali", sans-serif;
  font-size: 12px;
  font-weight: 600;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: rgba(22, 20, 18, 0.62);
  margin-right: 4px;
}
.hidm-share-btn {
  appearance: none;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 14px;
  border-radius: 999px;
  border: 1px solid rgba(22, 20, 18, 0.18);
  background: #FBF7F3;
  color: #161412 !important;
  font-family: "Inter", "Noto Sans Bengali", sans-serif;
  font-size: 13px;
  font-weight: 500;
  line-height: 1.4;
  text-decoration: none !important;
  cursor: pointer;
  transition: border-color 0.15s ease, color 0.15s ease, background-color 0.15s ease;
}
.hidm-share-btn:hover,
.hidm-share-btn:focus-visible {
  border-color: #e8501c;
  color: #e8501c !important;
  outline: none;
}
.hidm-share-btn.is-copied {
  background: #161412;
  border-color: #161412;
  color: #FBF7F3 !important;
}
"""
    (OUTPUT_DIR / "assets" / "prose.css").write_text(prose_css.strip() + "\n", encoding="utf-8")

    site_js = """(() => {
  // 1. Reveal Framer appear-animated blocks smoothly (excluding sr-only labels & rmc-card animated layers)
  const hiddenBlocks = Array.from(document.querySelectorAll('[style*="opacity:0"], [style*="opacity: 0"]'))
    .filter((el) => el.getAttribute("data-framer-name") !== "Screen reader label" && !el.closest(".rmc-card"));
  const revealEl = (el) => {
    if (el.dataset.hidmRevealed) return;
    el.dataset.hidmRevealed = "1";
    const isBook = el.closest('[data-framer-name="Letter Book"]');
    if (isBook) {
      el.classList.add("hidm-book-inner");
      el.style.opacity = "1";
      el.style.transform = "translateY(0px) rotateX(-24deg) rotateZ(0deg) translateX(0px)";
    } else {
      el.classList.add("hidm-reveal");
      el.style.opacity = "1";
      el.style.transform = "none";
    }
  };

  if ("IntersectionObserver" in window) {
    const io = new IntersectionObserver((entries) => {
      for (const entry of entries) {
        if (entry.isIntersecting) {
          revealEl(entry.target);
          io.unobserve(entry.target);
        }
      }
    }, { threshold: 0.05, rootMargin: "40px 0px" });
    hiddenBlocks.forEach((el) => {
      if (el.closest('[data-framer-name="Stack"]')) {
        revealEl(el);
      } else {
        io.observe(el);
      }
    });
    // Fallback so elements near top or below viewport settle cleanly
    setTimeout(() => hiddenBlocks.forEach(revealEl), 1200);
  } else {
    hiddenBlocks.forEach(revealEl);
  }

  // 2. Reading progress bar on letter pages
  const bar = document.querySelector(".marginalia-progress-fill");
  if (bar) {
    const updateProgress = () => {
      const doc = document.documentElement;
      const scrollTop = window.scrollY || doc.scrollTop;
      const maxScroll = Math.max(1, doc.scrollHeight - window.innerHeight);
      const pct = Math.min(1, Math.max(0, scrollTop / maxScroll));
      bar.style.transform = "scaleX(" + pct.toFixed(4) + ")";
    };
    window.addEventListener("scroll", updateProgress, { passive: true });
    updateProgress();
  }

  // 3. Newsletter subscribe form handler (works across sidebar, home, and /sign-up)
  document.querySelectorAll("form").forEach((form) => {
    form.setAttribute("data-framer-form-hydrated", "true");
    form.addEventListener("submit", async (ev) => {
      ev.preventDefault();
      const emailInput = form.querySelector('input[type="email"], input[name="email"]');
      const email = emailInput ? emailInput.value.trim() : "";
      if (!email || !/^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$/.test(email)) {
        if (emailInput) {
          emailInput.focus();
          emailInput.reportValidity?.();
        }
        return;
      }

      // Check honeypot fields
      const honeypots = Array.from(form.querySelectorAll('input[type="text"]'));
      if (honeypots.some((hp) => hp.value && hp.value.trim() !== "")) {
        return;
      }

      const btn = form.querySelector('button[type="submit"], button');
      const labelSpan = btn ? btn.querySelector("span") : null;
      const origLabel = labelSpan ? labelSpan.textContent : "";
      if (btn) {
        btn.disabled = true;
        btn.style.opacity = "0.7";
      }
      if (labelSpan) labelSpan.textContent = "Subscribing…";

      let msg = form.parentElement.querySelector(".hidm-subscribe-status");
      if (!msg) {
        msg = document.createElement("p");
        msg.className = "hidm-subscribe-status";
        form.parentElement.appendChild(msg);
      }

      try {
        const resp = await fetch("/_api/forms/subscribe", {
          method: "POST",
          headers: { "Content-Type": "application/json", Accept: "application/json" },
          body: JSON.stringify({
            email,
            sourcePage: window.location.pathname,
            subscribedAt: new Date().toISOString(),
          }),
        });
        const data = await resp.json().catch(() => ({}));
        if (resp.ok && data.ok) {
          form.reset();
          try { localStorage.setItem("hidm_subscribed_email", email); } catch (_) {}
          msg.style.color = "var(--token-sOPqJHfMr, #e8501c)";
          msg.textContent = "Subscribed — thank you for reading Heart in Draft Mode.";
        } else {
          msg.style.color = "#b91c1c";
          msg.textContent = data.error || "Could not subscribe right now — please try again.";
        }
      } catch (_) {
        msg.style.color = "#b91c1c";
        msg.textContent = "Network error — please try again in a moment.";
      } finally {
        if (btn) {
          btn.disabled = false;
          btn.style.opacity = "1";
        }
        if (labelSpan && origLabel) labelSpan.textContent = origLabel;
      }
    });
  });

  // 4. Typo-tolerant fuzzy search in The Archive & Topic Hubs
  const searchInput = document.getElementById("hidm-archive-filter");
  const countBadge = document.getElementById("hidm-archive-count");
  if (searchInput) {
    const rows = Array.from(document.querySelectorAll('a[data-framer-name="Archive Row"], a.hidm-hub-card, .hidm-hub-grid .rmc-card'));
    const norm = (s) => (s || "").toLowerCase().normalize("NFKD").replace(/[^a-z0-9\\u0980-\\u09ff\\s]/g, " ").replace(/\\s+/g, " ").trim();
    const editDist = (a, b) => {
      if (Math.abs(a.length - b.length) > 2) return 99;
      const dp = Array.from({ length: a.length + 1 }, (_, i) => i);
      for (let j = 1; j <= b.length; j++) {
        let prev = dp[0];
        dp[0] = j;
        for (let i = 1; i <= a.length; i++) {
          const cur = dp[i];
          dp[i] = a[i - 1] === b[j - 1] ? prev : 1 + Math.min(prev, dp[i], dp[i - 1]);
          prev = cur;
        }
      }
      return dp[a.length];
    };
    const fuzzyMatch = (haystack, query) => {
      const q = norm(query);
      if (!q) return true;
      const h = norm(haystack);
      if (h.includes(q)) return true;
      const hWords = h.split(" ");
      const qTokens = q.split(" ");
      return qTokens.every((qt) =>
        hWords.some((hw) => hw.includes(qt) || (qt.length >= 4 && editDist(qt, hw.slice(0, qt.length + 1)) <= 1) || (qt.length >= 5 && editDist(qt, hw) <= 2))
      );
    };
    const applyFilter = () => {
      const q = searchInput.value;
      let shown = 0;
      rows.forEach((row) => {
        const hay = row.dataset.search || row.textContent;
        const ok = fuzzyMatch(hay, q);
        row.style.display = ok ? "" : "none";
        if (ok) shown++;
      });
      if (countBadge) countBadge.textContent = shown + " of " + rows.length;
    };
    searchInput.addEventListener("input", applyFilter);
    const params = new URLSearchParams(window.location.search);
    if (params.get("q")) {
      searchInput.value = params.get("q");
      applyFilter();
    }
  }

  // 5. Real human visitor counter in footer (bot-filtered, zero fake numbers)
  const visitorEls = Array.from(document.querySelectorAll("[data-hidm-visitors]"));
  if (visitorEls.length > 0) {
    const setVisitorText = (val) => {
      const text = typeof val === "number" && Number.isFinite(val) ? val.toLocaleString("en-US") : "—";
      visitorEls.forEach((el) => {
        el.textContent = text;
      });
    };

    fetch("/api/visitors", { method: "GET", cache: "no-store" })
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => {
        if (d && d.ok && typeof d.count === "number") setVisitorText(d.count);
      })
      .catch(() => {});

    const alreadyCounted = (() => {
      try {
        return localStorage.getItem("hidm_visitor_counted_v1") === "1";
      } catch {
        return false;
      }
    })();

    const isAutomated =
      navigator.webdriver === true ||
      /headless|phantom|playwright|puppeteer|selenium|webdriver|bot|crawl|spider/i.test(navigator.userAgent || "") ||
      window.screen.width < 200 ||
      window.screen.height < 200;

    if (!alreadyCounted && !isAutomated) {
      const mountedAt = Date.now();
      let sent = false;
      const events = ["pointerdown", "pointermove", "touchstart", "keydown", "wheel", "scroll"];

      const onHumanActivity = (ev) => {
        if (sent || document.visibilityState !== "visible") return;
        const dt = Date.now() - mountedAt;
        if (dt < 80) return;
        sent = true;
        events.forEach((name) => window.removeEventListener(name, onHumanActivity, true));

        fetch("/api/visitors", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            sw: window.screen.width,
            sh: window.screen.height,
            langs: Array.isArray(navigator.languages) ? navigator.languages.slice(0, 3) : [navigator.language || "en"],
            webdriver: Boolean(navigator.webdriver),
            eventType: ev.type,
            dt,
          }),
        })
          .then((r) => (r.ok ? r.json() : null))
          .then((d) => {
            if (d && d.ok && typeof d.count === "number") {
              setVisitorText(d.count);
              try {
                localStorage.setItem("hidm_visitor_counted_v1", "1");
              } catch {}
            }
          })
          .catch(() => {});
      };

      events.forEach((name) => window.addEventListener(name, onHumanActivity, { capture: true, passive: true }));
    }
  }

  // 6. Reader Share buttons (Copy Link clipboard + feedback state)
  const copyButtons = Array.from(document.querySelectorAll("[data-hidm-copy-url]"));
  if (copyButtons.length) {
    const fallbackCopy = (text) => {
      const ta = document.createElement("textarea");
      ta.value = text;
      ta.setAttribute("readonly", "");
      ta.style.position = "fixed";
      ta.style.top = "-9999px";
      ta.style.opacity = "0";
      document.body.appendChild(ta);
      ta.select();
      let ok = false;
      try {
        ok = document.execCommand("copy");
      } catch (_) {}
      ta.remove();
      return ok;
    };

    copyButtons.forEach((btn) => {
      const defaultLabel = btn.textContent || "Copy Link";
      let resetTimer = null;
      btn.addEventListener("click", async () => {
        const targetUrl = btn.getAttribute("data-hidm-copy-url") || window.location.href;
        let copied = false;
        try {
          if (navigator.clipboard && window.isSecureContext) {
            await navigator.clipboard.writeText(targetUrl);
            copied = true;
          }
        } catch (_) {}
        if (!copied) {
          copied = fallbackCopy(targetUrl);
        }
        if (copied) {
          btn.textContent = "Copied \u2713";
          btn.classList.add("is-copied");
          if (resetTimer) window.clearTimeout(resetTimer);
          resetTimer = window.setTimeout(() => {
            btn.textContent = defaultLabel;
            btn.classList.remove("is-copied");
          }, 2000);
        }
      });
    });
  }

  // 7. Reading Morph Cards (spring-driven Continue Reading cards + scene carousel)
  const rmcCards = Array.from(document.querySelectorAll(".rmc-card"));
  if (rmcCards.length) {
    const R_OUT = 22;
    const INSET = 7;
    const R_IN = R_OUT - INSET;
    const OMEGA = 6;
    const clamp01 = (x) => (x < 0 ? 0 : x > 1 ? 1 : x);
    const lerp = (a, b, t) => a + (b - a) * t;
    const seg = (x, a, b) => {
      const t = clamp01((x - a) / (b - a));
      return t * t * (3 - 2 * t);
    };
    const springStep = (x, v, targetVal, omega, dt) => {
      const d = x - targetVal;
      const c = v + omega * d;
      const e = Math.exp(-omega * dt);
      return [targetVal + (d + c * dt) * e, (c - omega * (d + c * dt)) * e];
    };
    const ringOffset = (j, s, n) => {
      const k = j + n * Math.round((s - j) / n);
      return k - s;
    };
    const lead = (p, k) => 1 - Math.pow(1 - clamp01(p), k);
    const inkCut = (y, h, fb) => {
      const cut = Math.min(Math.max(fb - y, 0), h);
      return [h - cut, cut];
    };

    const mq = window.matchMedia("(prefers-reduced-motion: reduce)");

    rmcCards.forEach((card) => {
      const ghostA = card.querySelector(".rmc-ghost-a");
      const ghostB = card.querySelector(".rmc-ghost-b");
      if (!ghostA || !ghostB) return;

      const L = {
        frame: card.querySelector(".rmc-frame"),
        scrim: card.querySelector(".rmc-scrim"),
        ctl: card.querySelector(".rmc-ctl"),
        title: card.querySelector("[data-rmc-live='title']"),
        author: card.querySelector("[data-rmc-live='author']"),
        btn: card.querySelector(".rmc-btn"),
        btnShadow: card.querySelector(".rmc-btnshadow"),
        glass: card.querySelector(".rmc-glass"),
        solid: card.querySelector(".rmc-solid"),
        labelL: card.querySelector(".rmc-bl-l"),
        labelD: card.querySelector(".rmc-bl-d"),
        syn: card.querySelector(".rmc-live.rmc-syn"),
        slides: Array.from(card.querySelectorAll(".rmc-slide")),
        stats: Array.from(card.querySelectorAll("[data-rmc-live-stat]")),
        dividers: Array.from(card.querySelectorAll("[data-rmc-div]")),
        dots: Array.from(card.querySelectorAll(".rmc-dot")),
      };

      const n = Math.max(L.slides.length, 1);
      const anim = { m: 0, mv: 0, s: 0, sv: 0, raf: 0, last: 0, reduced: mq.matches };
      const target = { m: 0, s: 0 };
      let hovered = false;
      let focusOpen = false;
      let tapped = false;
      let index = 0;
      let geo = null;

      const updateDots = () => {
        const cur = ((index % n) + n) % n;
        L.dots.forEach((dot, j) => dot.setAttribute("aria-current", j === cur ? "true" : "false"));
        L.slides.forEach((img, j) => {
          if (j === cur) {
            img.removeAttribute("aria-hidden");
          } else {
            img.setAttribute("aria-hidden", "true");
          }
        });
      };

      const draw = () => {
        if (!geo) return;
        const s = anim.s;
        const m = seg(anim.m, 0, 1);
        const mf = lead(m, 1.5);
        const mt = lead(m, 2.4);
        const mb = lead(m, 3);
        const at = (p, k) => ({
          x: lerp(p[0].x, p[1].x, k),
          y: lerp(p[0].y, p[1].y, k),
          w: lerp(p[0].w, p[1].w, k),
          h: lerp(p[0].h, p[1].h, k),
        });
        const place = (el, b) => {
          el.style.transform = "translate3d(" + b.x + "px," + b.y + "px,0)";
        };
        const ink = (el, b, fb) => {
          const c = inkCut(b.y, b.h, fb);
          const l = el.children[0];
          const d = el.children[1];
          if (l) l.style.clipPath = "inset(-6px -40px " + c[0] + "px -40px)";
          if (d) d.style.clipPath = "inset(" + c[1] + "px -40px -6px -40px)";
        };

        const f = at(geo.frame, mf);
        const fb = f.y + f.h;
        if (L.frame) {
          place(L.frame, f);
          L.frame.style.width = f.w + "px";
          L.frame.style.height = f.h + "px";
          L.frame.style.borderRadius = lerp(R_OUT + 1, R_IN, mf) + "px";
        }
        if (L.scrim) L.scrim.style.opacity = String(1 - seg(m, 0, 0.5));
        const ctl = seg(m, 0.9, 1);
        if (L.ctl) {
          L.ctl.style.opacity = String(ctl);
          L.ctl.style.pointerEvents = ctl > 0.6 ? "auto" : "none";
        }
        L.slides.forEach((img, j) => {
          const o = ringOffset(j, s, n);
          const near = Math.abs(o) < 0.999;
          img.style.transform = "translate3d(" + (near ? o * f.w : 2 * f.w) + "px,0,0)";
          img.style.visibility = near ? "visible" : "hidden";
        });

        const t = at(geo.title, mt);
        if (L.title) {
          place(L.title, t);
          L.title.style.width = t.w + 1 + "px";
          L.title.style.fontSize = lerp(21, 24, mt) + "px";
          ink(L.title, t, fb);
        }
        const a = at(geo.author, mt);
        if (L.author) {
          place(L.author, a);
          L.author.style.width = a.w + 1 + "px";
          ink(L.author, a, fb);
        }
        const b = at(geo.btn, mb);
        const cut = inkCut(b.y, b.h, fb);
        if (L.btn) {
          place(L.btn, b);
          L.btn.style.width = b.w + "px";
          L.btn.style.height = b.h + "px";
        }
        if (L.btnShadow) {
          place(L.btnShadow, b);
          L.btnShadow.style.width = b.w + "px";
          L.btnShadow.style.height = b.h + "px";
          L.btnShadow.style.opacity = String(cut[1] / Math.max(b.h, 1));
        }
        const topClip = "inset(0 0 " + cut[0] + "px 0)";
        const bottomClip = "inset(" + cut[1] + "px 0 0 0)";
        if (L.glass) L.glass.style.clipPath = topClip;
        if (L.labelL) L.labelL.style.clipPath = topClip;
        if (L.solid) L.solid.style.clipPath = bottomClip;
        if (L.labelD) L.labelD.style.clipPath = bottomClip;

        geo.stats.forEach((p, i) => {
          const el = L.stats[i];
          if (!el) return;
          const r = at(p, m);
          place(el, r);
          const restOnly = el.getAttribute("data-rest-only") === "1";
          el.style.opacity = String(restOnly ? 1 - seg(m, 0, 0.25) : 1);
          ink(el, r, fb);
        });
        geo.dividers.forEach((d, i) => {
          const el = L.dividers[i];
          if (!el) return;
          place(el, d);
          el.style.height = d.h + "px";
          el.style.opacity = String(1 - seg(m, 0, 0.2));
        });
        const syn = seg(m, 0.84, 1);
        if (L.syn && geo.synopsis) {
          L.syn.style.transform = "translate3d(" + geo.synopsis.x + "px," + (geo.synopsis.y + (1 - syn) * 8) + "px,0)";
          L.syn.style.width = geo.synopsis.w + "px";
          L.syn.style.opacity = String(syn);
        }
      };

      const measure = () => {
        const cr = card.getBoundingClientRect();
        if (!cr.width || !cr.height) return;
        const r = (el) => {
          if (!el) return { x: 0, y: 0, w: 0, h: 0 };
          const q = el.getBoundingClientRect();
          return { x: q.left - cr.left, y: q.top - cr.top, w: q.width, h: q.height };
        };
        const statsA = Array.from(ghostA.querySelectorAll(".rmc-gs")).map(r);
        const statsBEls = Array.from(ghostB.querySelectorAll(".rmc-gs")).map(r);
        let bi = 0;
        const pairs = statsA.map((sa, i) => {
          const liveEl = L.stats[i];
          const restOnly = liveEl && liveEl.getAttribute("data-rest-only") === "1";
          if (restOnly) {
            const prev = statsBEls[Math.max(bi - 1, 0)] || sa;
            const prevA = statsA[Math.max(i - 1, 0)];
            return [sa, { x: prev.x + (sa.x - prevA.x), y: prev.y, w: sa.w, h: sa.h }];
          }
          const sb = statsBEls[bi++] || sa;
          return [sa, sb];
        });
        geo = {
          frame: [{ x: -1, y: -1, w: cr.width + 2, h: cr.height + 2 }, r(ghostB.querySelector(".rmc-gframe"))],
          title: [r(ghostA.querySelector(".rmc-t")), r(ghostB.querySelector(".rmc-t"))],
          author: [r(ghostA.querySelector(".rmc-a")), r(ghostB.querySelector(".rmc-a"))],
          btn: [r(ghostA.querySelector(".rmc-gbtn")), r(ghostB.querySelector(".rmc-gbtn"))],
          stats: pairs,
          dividers: Array.from(ghostA.querySelectorAll(".rmc-gdiv")).map(r),
          synopsis: r(ghostB.querySelector(".rmc-syn")),
        };
        draw();
      };

      const kick = () => {
        if (anim.raf) return;
        anim.last = 0;
        const step = (now) => {
          const dt = anim.last ? Math.min((now - anim.last) / 1000, 1 / 30) : 1 / 60;
          anim.last = now;
          if (anim.reduced) {
            anim.m = target.m; anim.mv = 0; anim.s = target.s; anim.sv = 0;
          } else {
            const mm = springStep(anim.m, anim.mv, target.m, OMEGA, dt);
            anim.m = mm[0]; anim.mv = mm[1];
            const ss = springStep(anim.s, anim.sv, target.s, 7.5, dt);
            anim.s = ss[0]; anim.sv = ss[1];
          }
          const settled =
            Math.abs(anim.m - target.m) < 5e-4 &&
            Math.abs(anim.mv) < 5e-3 &&
            Math.abs(anim.s - target.s) < 5e-4 &&
            Math.abs(anim.sv) < 5e-3;
          if (settled) {
            anim.m = target.m; anim.mv = 0; anim.s = target.s; anim.sv = 0;
          }
          draw();
          anim.raf = settled ? 0 : requestAnimationFrame(step);
        };
        anim.raf = requestAnimationFrame(step);
      };

      const syncOpen = () => {
        const isOpen = hovered || focusOpen || tapped;
        card.setAttribute("data-open", isOpen ? "true" : "false");
        target.m = isOpen ? 1 : 0;
        kick();
      };

      const go = (delta) => {
        index += delta;
        target.s = index;
        updateDots();
        kick();
      };

      const goTo = (j) => {
        const cur = ((index % n) + n) % n;
        let d = j - cur;
        if (d > n / 2) d -= n;
        if (d < -n / 2) d += n;
        go(d);
      };

      card.addEventListener("pointerenter", (e) => {
        if (e.pointerType === "mouse") { hovered = true; syncOpen(); }
      });
      card.addEventListener("pointerleave", (e) => {
        if (e.pointerType === "mouse") { hovered = false; syncOpen(); }
      });
      card.addEventListener("pointerup", (e) => {
        if (e.pointerType === "mouse") return;
        if (e.target.closest("button, a")) return;
        tapped = !tapped;
        syncOpen();
      });
      card.addEventListener("focusin", (e) => {
        let visible = false;
        try { visible = e.target.matches(":focus-visible"); } catch (_) { visible = true; }
        if (visible) { focusOpen = true; syncOpen(); }
      });
      card.addEventListener("focusout", (e) => {
        if (!card.contains(e.relatedTarget)) { focusOpen = false; syncOpen(); }
      });
      card.addEventListener("keydown", (e) => {
        if (e.key === "Escape") { focusOpen = false; tapped = false; syncOpen(); return; }
        const isOpen = hovered || focusOpen || tapped;
        if (!isOpen) return;
        if (e.key === "ArrowRight") { e.preventDefault(); go(1); }
        else if (e.key === "ArrowLeft") { e.preventDefault(); go(-1); }
      });

      const prevBtn = card.querySelector("[data-rmc-prev]");
      const nextBtn = card.querySelector("[data-rmc-next]");
      if (prevBtn) prevBtn.addEventListener("click", (e) => { e.stopPropagation(); go(-1); });
      if (nextBtn) nextBtn.addEventListener("click", (e) => { e.stopPropagation(); go(1); });
      L.dots.forEach((dot, j) => {
        dot.addEventListener("click", (e) => { e.stopPropagation(); goTo(j); });
      });

      document.addEventListener("pointerdown", (e) => {
        if (tapped && !card.contains(e.target)) { tapped = false; syncOpen(); }
      });

      mq.addEventListener("change", () => { anim.reduced = mq.matches; });

      measure();
      if ("ResizeObserver" in window) {
        const ro = new ResizeObserver(() => measure());
        ro.observe(card);
        card.querySelectorAll(".rmc-ghost .rmc-t, .rmc-ghost .rmc-a, .rmc-ghost .rmc-gbtn, .rmc-ghost .rmc-gs, .rmc-ghost .rmc-syn, .rmc-ghost .rmc-gframe")
          .forEach((el) => ro.observe(el));
      }
      if (document.fonts && document.fonts.ready) {
        document.fonts.ready.then(() => measure());
      }
      updateDots();
    });
  }

  // 8. Cue 3D Book Carousel Reading Mode (CSS 3D shelf + rise-and-swing spread)
  const bookStages = Array.from(document.querySelectorAll("[data-bc-stage]"));
  if (bookStages.length) {
    const OPEN_W = 230;
    const GAP = 76;
    const smoothstep = (t) => (t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2);

    bookStages.forEach((stage) => {
      const wrappers = Array.from(stage.querySelectorAll(".bc-wrapper"));
      if (!wrappers.length) return;
      const header = stage.querySelector(".bc-header");
      const titleEl = stage.querySelector(".bc-title");
      const closeBtn = stage.querySelector(".bc-close");
      const progressBar = stage.querySelector(".bc-progress-bar");
      const prevBtn = stage.querySelector("[data-bc-prev]");
      const nextBtn = stage.querySelector("[data-bc-next]");
      const sceneEl = stage.querySelector(".bc-scene") || stage;
      const section = stage.closest(".hidm-books-section, .hidm-hub-shell") || document;
      const indexCards = Array.from(section.querySelectorAll(".hidm-book-card[data-bc-jump]"));

      const n = wrappers.length;
      const initialIndex = Math.max(0, Math.min(n - 1, parseInt(stage.getAttribute("data-bc-initial") || "1", 10)));
      const spineWidths = wrappers.map((w) => parseFloat(w.getAttribute("data-spine-w") || "48"));
      const rotZs = wrappers.map((w) => parseFloat(w.getAttribute("data-rot-z") || "0"));
      const titles = wrappers.map((w) => w.getAttribute("data-title") || "");
      const glowColors = [
        "rgba(158, 51, 23, 0.22)",
        "rgba(25, 32, 65, 0.20)",
        "rgba(36, 58, 48, 0.22)",
      ];
      let lastActiveIdx = -1;
      const orbEl = stage.querySelector(".bc-ambient-orb");

      const st = {
        target: initialIndex,
        current: initialIndex,
        dragging: false,
        moved: false,
        startX: 0,
        scrollStart: 0,
        opened: -1,
        openness: new Array(n).fill(0),
      };

      const clampIdx = (v) => Math.max(0, Math.min(v, n - 1));

      const setReading = (idx) => {
        st.opened = idx;
        const isOpen = idx !== -1;
        stage.setAttribute("data-reading", isOpen ? "true" : "false");
        if (header) header.classList.toggle("hidden", isOpen);
        if (closeBtn) closeBtn.classList.toggle("visible", isOpen);
      };

      const step = () => {
        st.current += (st.target - st.current) * 0.08;

        const positions = [];
        let left = 0;
        for (let i = 0; i < n; i++) {
          positions[i] = left;
          const diff = i - st.current;
          const openness = Math.max(0, 1 - Math.abs(diff));
          const eo = smoothstep(openness);
          const w = spineWidths[i] + eo * (OPEN_W - spineWidths[i]);
          left += w + GAP;
        }

        const getCenter = (i, prog) => {
          const d = i - prog;
          const openness = Math.max(0, 1 - Math.abs(d));
          const eo = smoothstep(openness);
          const w = spineWidths[i] + eo * (OPEN_W - spineWidths[i]);
          return positions[i] + w / 2;
        };

        const prev = clampIdx(Math.floor(st.current));
        const next = Math.min(n - 1, prev + 1);
        const frac = st.current - prev;
        const c1 = getCenter(prev, st.current);
        const c2 = getCenter(next, st.current);
        const cameraX = c1 * (1 - frac) + c2 * frac;

        const activeIndex = clampIdx(Math.round(st.current));
        if (activeIndex !== lastActiveIdx) {
          lastActiveIdx = activeIndex;
          if (titleEl) {
            titleEl.textContent = titles[activeIndex];
            if (typeof gsap !== "undefined") {
              gsap.fromTo(titleEl, { y: 8, opacity: 0.25 }, { y: 0, opacity: 1, duration: 0.45, ease: "power3.out", overwrite: "auto" });
            }
          }
          if (orbEl && typeof gsap !== "undefined") {
            gsap.to(stage, { "--bc-glow": glowColors[activeIndex % glowColors.length], duration: 0.65, ease: "power2.out" });
          } else {
            stage.style.setProperty("--bc-glow", glowColors[activeIndex % glowColors.length]);
          }
        }
        indexCards.forEach((card, idx) => {
          card.classList.toggle("is-selected", idx === activeIndex);
        });

        wrappers.forEach((el, i) => {
          const diff = i - st.current;
          const openness = Math.max(0, 1 - Math.abs(diff));
          const eo = smoothstep(openness);

          let x = positions[i] - cameraX + (1 - eo) * (spineWidths[i] / 2);
          let z = eo * 60;
          let y = 0;
          const rotateY = (1 - eo) * 90;
          const zIndex = Math.round(100 - Math.abs(diff) * 10);
          const scale = 1 + eo * 0.05;
          const rotZ = rotZs[i] * (1 - eo);

          const openTarget = st.opened === i ? 1 : 0;
          st.openness[i] += (openTarget - st.openness[i]) * 0.07;
          const cOpen = st.openness[i];

          const riseP = Math.min(1, cOpen * 2);
          const swingP = Math.max(0, (cOpen - 0.5) * 2);
          const easeRise = smoothstep(riseP);
          const easeSwing = smoothstep(swingP);

          x += easeSwing * (OPEN_W / 2);
          z += easeRise * 150;
          y += easeRise * -48;

          el.style.zIndex = String(zIndex);
          el.style.transform =
            "translateX(" + x + "px) translateY(" + y + "px) translateZ(" + z + "px) scale(" + scale + ") rotateZ(" + rotZ + "deg)";

          const inner = el.querySelector(".bc-book");
          if (inner) inner.style.transform = "rotateY(" + rotateY + "deg)";

          const hinge = el.querySelector(".bc-hinge");
          if (hinge) hinge.style.transform = "translateZ(" + spineWidths[i] / 2 + "px) rotateY(" + easeSwing * -140 + "deg)";

          const spine = el.querySelector(".bc-spine");
          if (spine) spine.style.filter = "brightness(" + (0.62 + eo * 0.38) + ")";
        });

        if (progressBar && n > 1) {
          progressBar.style.width = (st.current / (n - 1)) * 100 + "%";
        }
        requestAnimationFrame(step);
      };
      requestAnimationFrame(step);

      wrappers.forEach((el, i) => {
        el.querySelectorAll(".bc-page-link").forEach((lnk) => {
          lnk.addEventListener("click", (e) => e.stopPropagation());
          lnk.addEventListener("pointerdown", (e) => e.stopPropagation());
        });
        el.addEventListener("click", () => {
          if (st.moved) return;
          if (Math.round(st.current) === i) {
            setReading(st.opened === i ? -1 : i);
          } else {
            setReading(-1);
            st.target = i;
          }
        });
      });

      indexCards.forEach((card) => {
        const jIdx = parseInt(card.getAttribute("data-bc-jump") || "0", 10);
        card.querySelectorAll("a").forEach((lnk) => {
          lnk.addEventListener("click", (e) => e.stopPropagation());
        });
        card.addEventListener("click", () => {
          st.target = clampIdx(jIdx);
          setReading(jIdx);
        });
      });

      if (closeBtn) {
        closeBtn.addEventListener("click", (e) => {
          e.stopPropagation();
          setReading(-1);
        });
      }
      if (prevBtn) {
        prevBtn.addEventListener("click", (e) => {
          e.stopPropagation();
          setReading(-1);
          st.target = clampIdx(Math.round(st.target) - 1);
        });
      }
      if (nextBtn) {
        nextBtn.addEventListener("click", (e) => {
          e.stopPropagation();
          setReading(-1);
          st.target = clampIdx(Math.round(st.target) + 1);
        });
      }

      sceneEl.addEventListener(
        "wheel",
        (e) => {
          if (st.opened !== -1) return;
          if (Math.abs(e.deltaX) > Math.abs(e.deltaY)) {
            e.preventDefault();
            st.target = clampIdx(st.target + Math.sign(e.deltaX) * 0.35);
          }
        },
        { passive: false }
      );

      sceneEl.addEventListener("pointerdown", (e) => {
        if (e.target.closest("a, button")) return;
        st.dragging = true;
        st.moved = false;
        st.startX = e.clientX;
        st.scrollStart = st.target;
      });
      stage.addEventListener("pointermove", (e) => {
        const rect = stage.getBoundingClientRect();
        if (rect.width > 0 && rect.height > 0) {
          const px = ((e.clientX - rect.left) / rect.width * 100).toFixed(1) + "%";
          const py = ((e.clientY - rect.top) / rect.height * 100).toFixed(1) + "%";
          stage.style.setProperty("--mx", px);
          stage.style.setProperty("--my", py);
        }
      });
      window.addEventListener("pointermove", (e) => {
        if (!st.dragging || st.opened !== -1) return;
        const dx = e.clientX - st.startX;
        if (Math.abs(dx) > 5) st.moved = true;
        st.target = clampIdx(st.scrollStart + dx * -0.008);
      });
      const stopDrag = () => {
        st.dragging = false;
        window.setTimeout(() => { st.moved = false; }, 30);
      };
      window.addEventListener("pointerup", stopDrag);
      window.addEventListener("pointercancel", stopDrag);
    });
  }

  // 9. Framer + GSAP Editorial Motion System
  const reduceMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (typeof gsap !== "undefined" && !reduceMotion) {
    if (typeof ScrollTrigger !== "undefined") {
      gsap.registerPlugin(ScrollTrigger);
    }

    // Top scrubbed reading progress rail
    let rail = document.querySelector(".hidm-scroll-rail");
    if (!rail) {
      rail = document.createElement("div");
      rail.className = "hidm-scroll-rail";
      rail.setAttribute("aria-hidden", "true");
      document.body.appendChild(rail);
    }
    if (typeof ScrollTrigger !== "undefined") {
      gsap.to(rail, {
        scaleX: 1,
        ease: "none",
        scrollTrigger: {
          trigger: document.documentElement,
          start: "top top",
          end: "bottom bottom",
          scrub: 0.2,
        },
      });
    }

    // Hero entrance choreography
    const introSec = document.querySelector('section[data-framer-name="Introduction"]');
    if (introSec) {
      const heroEls = introSec.querySelectorAll('[data-framer-name="Issue Meta"], h1, p');
      if (heroEls.length) {
        gsap.from(heroEls, {
          y: 18,
          opacity: 0,
          duration: 0.72,
          stagger: 0.08,
          ease: "power3.out",
          clearProps: "transform,opacity",
        });
      }
    }

    if (typeof ScrollTrigger !== "undefined") {
      // Reveal editorial sections on scroll (Framer-like spring ease)
      const revealTargets = document.querySelectorAll(
        'section[data-framer-name="Pinned Letter"], section[data-framer-name="Letter Stack"], #archive [data-framer-name="Header"], .hidm-archive-toolbar, #books .hidm-books-header, .bc-stage, section[data-framer-name="Mission"]'
      );
      revealTargets.forEach((el) => {
        gsap.from(el, {
          y: 24,
          opacity: 0,
          duration: 0.75,
          ease: "power3.out",
          clearProps: "transform,opacity",
          scrollTrigger: {
            trigger: el,
            start: "top 88%",
            once: true,
          },
        });
      });

      // Staggered archive rows
      const archiveRows = document.querySelectorAll('#archive a[data-framer-name="Archive Row"]');
      if (archiveRows.length) {
        ScrollTrigger.batch(archiveRows, {
          start: "top 92%",
          once: true,
          onEnter: (batch) => {
            gsap.from(batch, {
              y: 16,
              opacity: 0,
              duration: 0.55,
              stagger: 0.04,
              ease: "power2.out",
              clearProps: "transform,opacity",
            });
          },
        });
      }

      // Staggered Book Shelf Index cards
      const bookCards = document.querySelectorAll(".hidm-book-card");
      if (bookCards.length) {
        ScrollTrigger.batch(bookCards, {
          start: "top 90%",
          once: true,
          onEnter: (batch) => {
            gsap.from(batch, {
              y: 20,
              opacity: 0,
              duration: 0.65,
              stagger: 0.1,
              ease: "power3.out",
              clearProps: "transform,opacity",
            });
          },
        });
      }
    }

    // Framer-style magnetic spring hover on CTA pills & shelf arrows
    document.querySelectorAll(".bc-nav-btn, .hidm-book-link.is-primary, .bc-close").forEach((btn) => {
      btn.addEventListener("pointermove", (e) => {
        const r = btn.getBoundingClientRect();
        const dx = ((e.clientX - r.left) / r.width - 0.5) * 6;
        const dy = ((e.clientY - r.top) / r.height - 0.5) * 6;
        gsap.to(btn, { x: dx, y: dy, duration: 0.25, ease: "power2.out", overwrite: "auto" });
      });
      btn.addEventListener("pointerleave", () => {
        gsap.to(btn, { x: 0, y: 0, duration: 0.55, ease: "elastic.out(1, 0.45)", overwrite: "auto" });
      });
    });
  }
})();
"""
    (OUTPUT_DIR / "assets" / "site.js").write_text(site_js, encoding="utf-8")


def upsert_meta(soup: BeautifulSoup, attr_key: str, attr_val: str, content: str) -> None:
    if not soup.head:
        return
    tag = soup.head.find("meta", attrs={attr_key: attr_val})
    if tag:
        tag["content"] = content
    else:
        tag = soup.new_tag("meta", attrs={attr_key: attr_val, "content": content})
        soup.head.append(tag)


def person_schema() -> Dict[str, object]:
    return {
        "@type": "Person",
        "@id": f"{SITE_URL}/#ayaan",
        "name": AUTHOR_NAME,
        "alternateName": [
            "Ayaan",
            "Ayan",
            "Ayyan",
            "Ayaan Aslam",
            "Aslam",
            "akaayaan",
            "aslam-byte",
            "aareeray",
            "Ayaan Kolkata",
            "Ayaan writer",
            "Heart in Draft Mode",
        ],
        "url": f"{SITE_URL}/about",
        "image": f"{SITE_URL}/images/ava.png",
        "email": f"mailto:{AUTHOR_EMAIL}",
        "jobTitle": "Writer & Software Developer",
        "description": (
            "Ayaan (also searched as Ayan, Ayyan, Ayaan Aslam, aareeray) is a writer and T-shaped software developer "
            "in Kolkata, India — creator of Heart in Draft Mode, writing slow-burn letters, Bengali & English fiction, "
            "Urdu/Hindi reflections, and philosophical essays on love and longing."
        ),
        "homeLocation": {"@type": "Place", "name": AUTHOR_LOCATION},
        "sameAs": [
            SOCIAL_X,
            SOCIAL_GITHUB,
            SOCIAL_INSTAGRAM,
            f"{SITE_URL}/",
        ],
    }


def prepare_shell_soup(
    template_rel: str,
    title: str,
    description: str,
    canonical_path: str = "/",
    og_type: str = "website",
    image_path: str = "/images/ava.png",
    keywords: str = "Ayaan, Heart in Draft Mode, Ayaan blog, Ayaan Kolkata, Bengali literature, philosophical essays, love letters",
    json_ld: Dict[str, object] | None = None,
    extra_meta: List[Tuple[str, str, str]] | None = None,
    lang: str = "en",
) -> BeautifulSoup:
    raw = (TEMPLATE_DIR / template_rel).read_text(encoding="utf-8")
    soup = BeautifulSoup(raw, "html.parser")

    if soup.html:
        soup.html["lang"] = lang

    # Strip Framer React runtime scripts & modulepreload links so static content isn't overwritten
    for s in soup.find_all("script"):
        src = s.get("src", "")
        sid = s.get("id", "")
        stype = s.get("type", "")
        if "script_main" in src or sid in ("__framer__handoverData", "__framer__appearAnimationsContent", "__framer__breakpoints") or stype == "framer/appear":
            s.decompose()
        elif s.string and ("__framer_force_showing_editorbar_since" in s.string or "framer_variant" in s.string or "data-framer-appear-animation" in str(s) or "var animator" in s.string):
            s.decompose()

    for lnk in list(soup.find_all("link")):
        rel = lnk.get("rel", [])
        if "modulepreload" in rel or "canonical" in rel:
            lnk.decompose()

    # Remove stale Framer generator / search-index meta tags
    for meta in list(soup.find_all("meta")):
        m_name = meta.get("name", "")
        if m_name in ("generator", "framer-search-index", "framer-search-index-fallback"):
            meta.decompose()

    canonical_url = f"{SITE_URL}{canonical_path}"
    abs_image = image_path if image_path.startswith("http") else f"{SITE_URL}{image_path.split('?')[0]}"

    # Update head metadata for full SEO & social sharing
    if soup.title:
        soup.title.string = title
    elif soup.head:
        t_tag = soup.new_tag("title")
        t_tag.string = title
        soup.head.append(t_tag)

    if soup.head:
        canon_tag = soup.new_tag("link", rel="canonical", href=canonical_url)
        soup.head.append(canon_tag)
        rss_tag = soup.new_tag("link", rel="alternate", type="application/rss+xml", title=f"{SITE_NAME} RSS Feed", href="/feed.xml")
        soup.head.append(rss_tag)
        sitemap_tag = soup.new_tag("link", rel="sitemap", type="application/xml", title="Sitemap", href="/sitemap.xml")
        soup.head.append(sitemap_tag)
        search_tag = soup.new_tag("link", rel="search", type="application/opensearchdescription+xml", title=SITE_NAME, href="/opensearch.xml")
        soup.head.append(search_tag)
        for preload_font in (
            "/fonts/gstatic/s/instrumentserif/v5/jizBRFtNs2ka5fXjeivQ4LroWlx-2zcZj1bIkNo.woff2",
            "/fonts/google/gf_09_IFSgHe1Tm95E3O8b5i2V8PGo80Luuw.woff2",
        ):
            if (OUTPUT_DIR / preload_font.lstrip("/")).is_file():
                soup.head.append(
                    soup.new_tag("link", rel="preload", **{"as": "font", "href": preload_font, "type": "font/woff2", "crossorigin": ""})
                )

    upsert_meta(soup, "name", "description", description)
    upsert_meta(soup, "name", "author", AUTHOR_NAME)
    upsert_meta(soup, "name", "keywords", keywords)
    upsert_meta(soup, "name", "robots", "index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1")

    upsert_meta(soup, "property", "og:type", og_type)
    upsert_meta(soup, "property", "og:site_name", SITE_NAME)
    upsert_meta(soup, "property", "og:locale", "bn_IN" if lang == "bn" else "en_US")
    upsert_meta(soup, "property", "og:url", canonical_url)
    upsert_meta(soup, "property", "og:title", title)
    upsert_meta(soup, "property", "og:description", description)
    upsert_meta(soup, "property", "og:image", abs_image)

    upsert_meta(soup, "name", "twitter:card", "summary_large_image")
    upsert_meta(soup, "name", "twitter:site", "@aareeray")
    upsert_meta(soup, "name", "twitter:creator", "@aareeray")
    upsert_meta(soup, "name", "twitter:title", title)
    upsert_meta(soup, "name", "twitter:description", description)
    upsert_meta(soup, "name", "twitter:image", abs_image)

    if extra_meta and soup.head:
        for attr_k, attr_v, val in extra_meta:
            soup.head.append(soup.new_tag("meta", attrs={attr_k: attr_v, "content": val}))

    if json_ld and soup.head:
        ld_tag = soup.new_tag("script", type="application/ld+json")
        ld_tag.string = json.dumps(json_ld, ensure_ascii=False)
        soup.head.append(ld_tag)

    # Favicon -> Ayaan's avatar if present
    if (OUTPUT_DIR / "images" / "ava.png").is_file():
        for lnk in soup.find_all("link"):
            rel = lnk.get("rel", [])
            if "icon" in rel or "apple-touch-icon" in rel:
                lnk["href"] = "/images/ava.png"

    # Ensure all images load cleanly with async decode on cards
    for img in soup.find_all("img"):
        if img.has_attr("loading"):
            del img["loading"]
        if not img.has_attr("decoding"):
            img["decoding"] = "async"

    # Inject prose CSS + vanilla runtime JS with content-hash cache-busting
    css_bytes = (OUTPUT_DIR / "assets" / "prose.css").read_bytes() if (OUTPUT_DIR / "assets" / "prose.css").is_file() else b""
    js_bytes = (OUTPUT_DIR / "assets" / "site.js").read_bytes() if (OUTPUT_DIR / "assets" / "site.js").is_file() else b""
    css_v = hashlib.md5(css_bytes).hexdigest()[:8]
    js_v = hashlib.md5(js_bytes).hexdigest()[:8]
    if soup.head:
        css_tag = soup.new_tag("link", rel="stylesheet", href=f"/assets/prose.css?v={css_v}")
        soup.head.append(css_tag)
    if soup.body:
        if (OUTPUT_DIR / "assets" / "gsap.min.js").is_file():
            soup.body.append(soup.new_tag("script", src="/assets/gsap.min.js", defer=True))
        if (OUTPUT_DIR / "assets" / "ScrollTrigger.min.js").is_file():
            soup.body.append(soup.new_tag("script", src="/assets/ScrollTrigger.min.js", defer=True))
        js_tag = soup.new_tag("script", src=f"/assets/site.js?v={js_v}", defer=True)
        soup.body.append(js_tag)

    return soup


def rebrand_chrome(soup: BeautifulSoup, posts: List[Dict[str, object]], pinned: Dict[str, object]) -> None:
    """Rebrand Top Bar, Sidebar, Socials, Pinned sidebar widget, and Footer uniformly across all pages."""
    # 1. Normalize internal navigation links cleanly
    for a in soup.find_all("a", href=True):
        href = a["href"]
        if href in ("./", "../"):
            if a.get("data-framer-name") == "Letters" or a.get_text(strip=True).startswith("Letters"):
                a["href"] = "/letters"
            else:
                a["href"] = "/"
        elif href in ("./about", "../about"):
            a["href"] = "/about"
        elif href in ("./sign-up", "../sign-up"):
            a["href"] = "/sign-up"
        elif "instagram.com" in href:
            a["href"] = SOCIAL_INSTAGRAM
            a["target"] = "_blank"
        elif "youtube.com" in href:
            a["href"] = SOCIAL_X
            a["target"] = "_blank"
        elif href.startswith("mailto:"):
            a["href"] = f"mailto:{AUTHOR_EMAIL}"

    # 2. Branded text replacements across chrome (Top Bar, Sidebar, Footer)
    replacements = {
        "from the desk of Tola Adebayo": f"from the desk of {AUTHOR_NAME}",
        "The Draft": SITE_NAME,
        "Letters on writing, audience and making a living from words. One long letter, every other Tuesday.": (
            "An Analogue Heartbeat in a Binary World. Long letters, stories & reflections from Kolkata."
        ),
        "YouTube": "X (Twitter)",
        "© 2026 The Draft. All letters reserved.": f"© 2026 {SITE_NAME} · {AUTHOR_NAME}. All letters reserved.",
    }
    for node in soup.find_all(string=True):
        if node.parent and node.parent.name in ("script", "style"):
            continue
        s = str(node)
        updated = s
        for old, new in replacements.items():
            if old in updated:
                updated = updated.replace(old, new)
        if updated != s:
            node.replace_with(updated)

    # 3. Sidebar letter count badge ("06" -> "23") & inject "Books" nav item
    nav_letters = soup.select_one('aside nav a[name="Letters"], aside nav a[data-framer-name="Letters"]')
    if nav_letters:
        for p in nav_letters.find_all("p"):
            if p.get_text(strip=True).isdigit():
                p.string = f"{len(posts):02d}"
        if not soup.select_one('aside nav a[data-framer-name="Books"]'):
            books_nav = BeautifulSoup(str(nav_letters), "html.parser").find("a")
            if books_nav:
                books_nav["data-framer-name"] = "Books"
                books_nav["href"] = "/books"
                if books_nav.has_attr("data-framer-page-link-current"):
                    del books_nav["data-framer-page-link-current"]
                h3_el = books_nav.find("h3")
                if h3_el:
                    h3_el.string = "Books"
                for p in books_nav.find_all("p"):
                    if p.get_text(strip=True):
                        p.string = f"{len(PUBLISHED_BOOKS):02d}"
                for sp in books_nav.find_all("span"):
                    if sp.has_attr("style"):
                        sp["style"] = re.sub(r"--framer-text-color:[^;]+", "--framer-text-color:var(--token-m29CqtcFk)", sp["style"])
                nav_letters.insert_after(books_nav)

    # 3b. Top Bar & Footer "Books" navigation links (preserve .ssr-variant wrappers for proper flex gap)
    for nav_a in list(soup.select('header nav a[href="/letters"], footer a[href="/letters"]')):
        if nav_a.find_parent(attrs={"class": "hidm-books-section"}):
            continue
        p_parent = nav_a.find_parent("p")
        if not p_parent or not p_parent.parent:
            continue
        target_container = (
            p_parent.parent
            if (p_parent.parent.name == "div" and p_parent.parent.get("data-framer-component-type") == "RichTextContainer")
            else p_parent
        )
        if target_container.parent and "ssr-variant" in (target_container.parent.get("class") or []):
            target_container = target_container.parent
        nxt = target_container.find_next_sibling()
        if nxt and nxt.find("a", href="/books"):
            continue
        b_copy = BeautifulSoup(str(target_container), "html.parser")
        b_link = b_copy.find("a")
        if b_link:
            b_link["href"] = "/books"
            if b_link.has_attr("data-framer-page-link-current"):
                del b_link["data-framer-page-link-current"]
            sp = b_link.find("span")
            if sp:
                sp.string = "Books"
                if sp.has_attr("style"):
                    sp["style"] = re.sub(r"--framer-text-color:[^;]+", "--framer-text-color:var(--token-m29CqtcFk)", sp["style"])
            else:
                b_link.string = "Books"
            first_child = next(iter(b_copy.contents), None)
            if first_child:
                target_container.insert_after(first_child)

    # 4. Sidebar Pinned item
    pinned_sidebar = soup.select_one('aside [data-framer-name="Pinned Item"]')
    if pinned_sidebar:
        pinned_sidebar["href"] = f"/letters/{pinned['slug']}"
        for sp in pinned_sidebar.find_all(["p", "span"]):
            if sp.get_text(strip=True):
                sp.string = str(pinned["title"])

    # 5. Forms -> local/serverless endpoint & clean Framer noscript blocker
    for form in soup.find_all("form"):
        form["action"] = "/_api/forms/subscribe"
        form["method"] = "POST"
        form["data-framer-form-hydrated"] = "true"
        for fs_script in form.find_all("script"):
            fs_script.decompose()
        for hidden in form.find_all(string=lambda t: t and "Enable JavaScript" in t):
            hidden.replace_with("")

    # 6. Footer -> real human-verified visitor counter
    legal = soup.select_one('[data-framer-name="Footer"] [data-framer-name="Legal"]') or soup.find("footer")
    if legal and not legal.select_one(".hidm-visitor-counter"):
        vc_box = soup.new_tag("div", **{"class": "hidm-visitor-counter", "aria-label": "Verified unique human visitors"})
        vc_dot = soup.new_tag("span", **{"class": "hidm-vc-dot", "aria-hidden": "true"})
        vc_label = soup.new_tag("span")
        vc_label.append("Real visitors: ")
        vc_num = soup.new_tag("strong", **{"data-hidm-visitors": ""})
        vc_num.string = "—"
        vc_label.append(vc_num)
        vc_box.append(vc_dot)
        vc_box.append(vc_label)
        legal.append(vc_box)


def replace_heading_variants(container: Tag, selector: str, new_text: str) -> None:
    for el in container.select(selector):
        # Framer SSR includes an empty dummy heading before the real one; remove empties
        if not el.get_text(strip=True):
            el.decompose()
            continue
        spans = el.find_all("span")
        if spans:
            spans[0].string = new_text
            for extra in spans[1:]:
                extra.decompose()
        else:
            el.string = new_text


def build_home_page(posts: List[Dict[str, object]], pinned: Dict[str, object]) -> None:
    home_ld = {
        "@context": "https://schema.org",
        "@graph": [
            person_schema(),
            {
                "@type": "WebSite",
                "@id": f"{SITE_URL}/#website",
                "url": f"{SITE_URL}/",
                "name": SITE_NAME,
                "alternateName": [
                    "Heart in Draft Mode",
                    "heartindraftmode",
                    "heartindraftmode.me",
                    "Heart in Draft",
                    "Heart Draft Mode",
                    "Hart in Draft Mode",
                    "Heart in Draft Mode by Ayaan",
                    "Bengali Blog",
                    "Bangla Blog",
                    "বাংলা ব্লগ",
                    "Ayaan's Blog",
                    "Ayaan Blog",
                    "Ayan Blog",
                ],
                "keywords": [
                    "Heart in Draft Mode",
                    "heartindraftmode",
                    "Bengali Blog",
                    "Bangla Blog",
                    "বাংলা ব্লগ",
                    "Bengali Opinion Blog",
                    "Bangla Golpo",
                    "বাংলা গল্প",
                    "Premer Golpo",
                    "Romantic Golpo",
                    "Choto Golpo",
                    "Heart in Draftt Mode",
                    "Hart in Draft Mode",
                    "Ayaan",
                    "Ayan",
                    "Ayyan",
                    "Ayaan Aslam",
                    "aareeray",
                    "akaayaan",
                    "Kolkata writer",
                    "Bengali love story",
                    "Bengali literature",
                    "Tilottama",
                    "Arko",
                    "Bidhatar Nirabata O Saralatar Danda",
                    "বিধাতার নীরবতা ও সরলতার দণ্ড",
                    "Harano Alor Prohore",
                    "হারানো আলোর প্রহরে",
                    "Dil Ke Do Kinare",
                    "Obhimaner Godhuli",
                    "অভিমানের গোধূলি",
                    "Nirabatar Nil Dewal",
                    "Rupantarer Antarale",
                    "Agar Shuru Se Shuru",
                    "philosophical essays on love",
                ],
                "potentialAction": {
                    "@type": "SearchAction",
                    "target": f"{SITE_URL}/?q={{search_term_string}}#archive",
                    "query-input": "required name=search_term_string",
                },
                "description": (
                    "Heart in Draft Mode by Ayaan — An Analogue Heartbeat in a Binary World. "
                    "Slow-burn letters, Bengali & English fiction, and philosophical essays from Kolkata."
                ),
                "publisher": {"@id": f"{SITE_URL}/#ayaan"},
                "inLanguage": ["en", "bn", "hi"],
            },
            {
                "@type": "Blog",
                "@id": f"{SITE_URL}/#blog",
                "url": f"{SITE_URL}/",
                "name": f"{SITE_NAME} — Letters by {AUTHOR_NAME}",
                "author": {"@id": f"{SITE_URL}/#ayaan"},
                "blogPost": [
                    {
                        "@type": "BlogPosting",
                        "headline": str(p["title"]),
                        "url": f"{SITE_URL}/letters/{p['slug']}",
                        "datePublished": str(p["date"]),
                        "author": {"@id": f"{SITE_URL}/#ayaan"},
                    }
                    for p in posts
                ],
            },
        ],
    }
    soup = prepare_shell_soup(
        "index.html",
        f"{SITE_NAME} — {AUTHOR_NAME}'s Bengali Blog, Letters & Essays (বাংলা ব্লগ)",
        f"{SITE_NAME} by {AUTHOR_NAME} ({AUTHOR_LOCATION}): Bengali blog (বাংলা ব্লগ), Bangla premer golpo, romantic golpo, choto golpo, and philosophical essays on love.",
        canonical_path="/",
        og_type="website",
        image_path="/images/bg.jpg" if (OUTPUT_DIR / "images" / "bg.jpg").is_file() else "/images/ava.png",
        keywords="Bengali Blog, Bangla Blog, বাংলা ব্লগ, Bangla Golpo, Premer Golpo, Romantic Golpo, Choto Golpo, Bengali Opinion Blog, Heart in Draft Mode, Ayaan, aareeray, Ayaan Kolkata, বিধাতার নীরবতা ও সরলতার দণ্ড, হারানো আলোর প্রহরে, অভিমানের গোধূলি, Dil Ke Do Kinare",
        json_ld=home_ld,
    )
    rebrand_chrome(soup, posts, pinned)

    # Introduction section
    intro = soup.select_one('section[data-framer-name="Introduction"]')
    if intro:
        meta = intro.select_one('[data-framer-name="Issue Meta"]')
        if meta:
            ps = meta.find_all("p")
            vals = [f"Archive Nº {len(posts):02d}", "2022 — 2026", AUTHOR_LOCATION]
            for p, val in zip(ps, vals):
                p.string = val
        replace_heading_variants(
            intro,
            "h1",
            "An Analogue Heartbeat in a Binary World.",
        )
        copy_box = intro.select_one('[data-framer-name="Intro Copy"]')
        if copy_box:
            for p in copy_box.find_all("p"):
                p.string = (
                    f"I’m {AUTHOR_NAME} — a writer and developer in {AUTHOR_LOCATION}. "
                    "Here live my slow-burn letters, Bengali & English fiction, and philosophical essays on love, longing, and being truly seen."
                )

    # Pinned Letter section
    pinned_sec = soup.select_one('section[data-framer-name="Pinned Letter"]')
    if pinned_sec:
        card = pinned_sec.select_one('a[data-framer-name="Pinned Card"]')
        if card:
            card["href"] = f"/letters/{pinned['slug']}"
            meta_box = card.select_one('[data-framer-name="Meta"]')
            if meta_box:
                ps = meta_box.find_all("p")
                if len(ps) >= 2:
                    ps[0].string = str(pinned["date_short"])
                    ps[1].string = str(pinned["category"])
            img = card.select_one("img")
            if img:
                img["src"] = str(pinned["cover"])
                img["alt"] = str(pinned["title"])
                if img.has_attr("srcset"):
                    del img["srcset"]
            t_row = card.select_one('[data-framer-name="Title Row"] h2')
            if t_row:
                t_row.string = str(pinned["title"])
            # Excerpt paragraph inside Pinned Card
            for p in card.find_all("p"):
                if p.parent and p.parent.get("data-framer-name") not in ("Meta",) and p.get_text(strip=True) not in ("→", "Start here"):
                    if len(p.get_text(strip=True)) > 20:
                        p.string = str(pinned["excerpt"])

    # Letter Stack (3D stacked books — show ALL 23 letters in a scrollable shelf)
    letter_stack_sec = soup.select_one('section[data-framer-name="Letter Stack"]')
    if letter_stack_sec:
        hdr_span = letter_stack_sec.select_one('[data-framer-name="Header"] span')
        if hdr_span:
            hdr_span.string = f"✦ The letters ({len(posts)})"
    stack = soup.select_one('section[data-framer-name="Letter Stack"] div[data-framer-name="Stack"]')
    if stack:
        book_template = stack.select_one('a[data-framer-name="Book Link"]')
        if book_template:
            book_template_html = str(book_template)
            book_colors = [
                ("#FBF7F3", "#161412", "rgba(22,20,18,0.55)"),
                ("#E8501C", "#161412", "rgba(22,20,18,0.7)"),
                ("#E2D6CC", "#161412", "rgba(22,20,18,0.55)"),
                ("#6E655E", "#FBF7F3", "rgba(251,247,243,0.65)"),
            ]
            # Remove existing template items
            for old_b in stack.select('a[data-framer-name="Book Link"]'):
                old_b.decompose()

            for idx, post in enumerate(posts):
                b_copy = BeautifulSoup(book_template_html, "html.parser").find("a")
                b_copy["href"] = f"/letters/{post['slug']}"
                face, ink, soft = book_colors[idx % len(book_colors)]

                for img in b_copy.find_all("img"):
                    img["src"] = str(post["cover"])
                    if img.has_attr("srcset"):
                        del img["srcset"]

                # Update each responsive book face inside ssr-variant
                for variant in b_copy.select(".ssr-variant"):
                    spans = variant.find_all("span")
                    if len(spans) >= 2:
                        spans[0].string = str(post["number"])
                        spans[0]["style"] = re.sub(r"color:[^;]+", f"color:{soft}", spans[0].get("style", ""))
                        spans[1].string = str(post["title"])
                        spans[1]["class"] = "hidm-book-title"
                        spans[1]["style"] = re.sub(
                            r'font-family:[^;]+',
                            'font-family:"Instrument Serif", "Tiro Bangla", "Noto Serif Bengali", Georgia, serif',
                            spans[1].get("style", ""),
                        )
                        if len(spans) >= 3:
                            spans[2].string = f"{post['category']} · {post['read_min']} min"
                            spans[2]["style"] = re.sub(r"color:[^;]+", f"color:{soft}", spans[2].get("style", ""))
                    # Update book spine colors
                    for div in variant.find_all("div"):
                        st = div.get("style", "")
                        if "translateZ(75px)" in st or "translateZ(48px)" in st:
                            st = re.sub(r"background:[^;]+", f"background:{face}", st)
                            st = re.sub(r"color:[^;]+", f"color:{ink}", st)
                            div["style"] = st
                stack.append(b_copy)

    # Archive section — render ALL 23 posts + typo-tolerant fuzzy search!
    arch_sec = soup.find(id="archive")
    if arch_sec:
        hdr = arch_sec.select_one('[data-framer-name="Header"]')
        sub_p = hdr.select_one("p") if hdr else None
        if sub_p:
            sub_p.string = f"All {len(posts)} letters & essays, newest first"
        if hdr:
            toolbar = soup.new_tag("div", attrs={"class": "hidm-archive-toolbar"})

            search_wrap = soup.new_tag("div", attrs={"class": "hidm-archive-search"})
            s_icon = BeautifulSoup(
                '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="8"></circle><line x1="21" y1="21" x2="16.65" y2="16.65"></line></svg>',
                "html.parser",
            ).find("svg")
            s_input = soup.new_tag(
                "input",
                attrs={
                    "id": "hidm-archive-filter",
                    "type": "search",
                    "placeholder": "Search letters, tags, Bengali / English titles (typos OK)…",
                    "aria-label": "Search archive letters",
                },
            )
            s_cnt = soup.new_tag("span", attrs={"id": "hidm-archive-count", "class": "hidm-archive-search-count"})
            s_cnt.string = f"{len(posts)} of {len(posts)}"
            if s_icon:
                search_wrap.append(s_icon)
            search_wrap.append(s_input)
            search_wrap.append(s_cnt)
            toolbar.append(search_wrap)

            pills_wrap = soup.new_tag("div", attrs={"class": "hidm-hub-pills", "aria-label": "Browse letters by topic"})
            all_pill = soup.new_tag("a", attrs={"href": "/letters", "class": "hidm-hub-pill is-active"})
            all_pill.string = f"All Letters ({len(posts)})"
            pills_wrap.append(all_pill)
            for hub in TOPIC_HUBS:
                hp = soup.new_tag("a", attrs={"href": str(hub["path"]), "class": "hidm-hub-pill"})
                hp.string = str(hub["label"])
                pills_wrap.append(hp)
            toolbar.append(pills_wrap)

            hdr.insert_after(toolbar)

        row_template = arch_sec.select_one('a[data-framer-name="Archive Row"]')
        if row_template and row_template.parent:
            row_template_html = str(row_template)
            list_parent = row_template.parent
            for old_r in list_parent.select('a[data-framer-name="Archive Row"]'):
                old_r.decompose()

            for post in posts:
                r_copy = BeautifulSoup(row_template_html, "html.parser").find("a")
                r_copy["href"] = f"/letters/{post['slug']}"
                tags_joined = " ".join(str(t) for t in (post["tags"] or []))
                r_copy["data-search"] = f"{post['title']} {post['slug'].replace('-', ' ')} {tags_joined} {post['excerpt']} {AUTHOR_NAME}"
                num_span = r_copy.select_one(".framer-rvg2nm span, .framer-rvg2nm p")
                if num_span:
                    num_span.string = str(post["number"])
                title_h3 = r_copy.select_one(".framer-l6icrv h3")
                if title_h3:
                    title_h3.string = str(post["title"])
                cat_p = r_copy.select_one(".framer-ifx6xq p")
                if cat_p:
                    cat_p.string = f"{post['category']} · {post['date_short']}"
                read_span = r_copy.select_one(".framer-2c0a4m span, .framer-2c0a4m p")
                if read_span:
                    read_span.string = f"{post['read_min']} min read"
                list_parent.append(r_copy)

    # Mission section copy
    mission_sec = soup.select_one('section[data-framer-name="Mission"]')
    if mission_sec:
        # Insert "Books written by Me" showcase right before Mission
        books_sec = BeautifulSoup(
            f'<section id="books" class="hidm-books-section" aria-labelledby="books-heading">'
            f'<div class="hidm-books-header">'
            f'<div>'
            f'<p class="hidm-books-eyebrow">Published Works · 03 Editions</p>'
            f'<h2 id="books-heading" class="hidm-books-heading">Books written by Me</h2>'
            f'</div>'
            f'<a href="/books" class="hidm-books-sub">View dedicated Books page \u2197</a>'
            f'</div>'
            f'{render_books_grid_html()}'
            f'</section>',
            "html.parser",
        ).find("section")
        if books_sec:
            mission_sec.insert_before(books_sec)

        replace_heading_variants(
            mission_sec,
            "h2",
            "Bridging the speed of the future with the soul of the past.",
        )
        for p in mission_sec.find_all("p"):
            if "Practical notes" in p.get_text():
                p.string = "Slow-burn essays in English, Bengali, and Hindi — written to mend misunderstandings and trap fleeting moments in sentences."

    # Home banner image -> bg.jpg if present
    if (OUTPUT_DIR / "images" / "bg.jpg").is_file():
        banner_img = soup.select_one('img[src*="mh1B6Tx0UcKg1yc8nDKsZke1Tr0"]')
        if banner_img:
            banner_img["src"] = "/images/bg.jpg"
            if banner_img.has_attr("srcset"):
                del banner_img["srcset"]

    (OUTPUT_DIR / "index.html").write_text(str(soup), encoding="utf-8")


def build_about_page(posts: List[Dict[str, object]], pinned: Dict[str, object]) -> None:
    about_ld = {
        "@context": "https://schema.org",
        "@graph": [
            person_schema(),
            {
                "@type": "ProfilePage",
                "@id": f"{SITE_URL}/about#profile",
                "url": f"{SITE_URL}/about",
                "name": f"About {AUTHOR_NAME} — {SITE_NAME}",
                "mainEntity": {"@id": f"{SITE_URL}/#ayaan"},
            },
        ],
    }
    soup = prepare_shell_soup(
        "about/index.html",
        f"About {AUTHOR_NAME} — {SITE_NAME}",
        f"About {AUTHOR_NAME} — Writer, T-shaped Software Developer & 90s Soul in {AUTHOR_LOCATION}. Creator of {SITE_NAME}.",
        canonical_path="/about",
        og_type="profile",
        image_path="/images/ava.png",
        keywords=f"Ayaan, About Ayaan, Ayaan Kolkata, {SITE_NAME}, aareeray, aslam-byte, writer developer",
        json_ld=about_ld,
    )
    rebrand_chrome(soup, posts, pinned)

    sec = soup.select_one('section[data-framer-name="About"]')
    if sec:
        top_bar = sec.select_one('[data-framer-name="Top Bar"]')
        if top_bar:
            ps = top_bar.find_all("p")
            if len(ps) >= 2:
                ps[0].string = "About the writer"
                ps[1].string = AUTHOR_LOCATION

        replace_heading_variants(
            sec,
            "h1",
            f"Hi, I’m {AUTHOR_NAME}. An Analogue Heartbeat in a Binary World.",
        )

        # Portrait image
        split = sec.select_one("div.framer-1nt4rc")
        if split:
            portrait = split.select_one("img")
            if portrait and (OUTPUT_DIR / "images" / "ava.png").is_file():
                portrait["src"] = "/images/ava.png"
                portrait["alt"] = f"{AUTHOR_NAME} portrait"
                if portrait.has_attr("srcset"):
                    del portrait["srcset"]

            # Bio paragraphs (select direct text paragraphs before Facts)
            bio_paragraphs = [
                "I navigate the high-speed lane of 2026 as a Gen Z creator, but my heart remains tethered to the 90s. In my world, technology is the tool, and philosophy is the architect.",
                "Writing, for me, is an act of restoration — like mending a torn button on a favorite shirt, or trapping the scent of a moment in a sentence. On Heart in Draft Mode, you’ll find the human essence behind the screen.",
                f"By day, I am a T-shaped developer based in {AUTHOR_LOCATION} working with Vue.js, Nest.js, Python, and AI. By night, I write long letters on love, memory, and quiet tenderness in English, Bengali, and Hindi.",
            ]
            # Find bio RichTextContainers (before Facts)
            bio_ps = []
            for p in split.find_all("p"):
                if p.find_parent(attrs={"data-framer-name": "Facts"}):
                    continue
                if p.find_parent("a"):
                    continue
                if p.get_text(strip=True):
                    bio_ps.append(p)
            for p, new_copy in zip(bio_ps, bio_paragraphs):
                p.string = new_copy

        # Facts grid
        facts_map = {
            "Based in": AUTHOR_LOCATION,
            "Writing since": "2022",
            "Letters sent": str(len(posts)),
            "Readers": "Kolkata & beyond",
            "Reply to": AUTHOR_EMAIL,
        }
        facts = sec.select_one('[data-framer-name="Facts"]')
        if facts:
            for item in facts.find_all("div", recursive=False):
                fname = item.get("data-framer-name", "")
                if fname == "Letters sent":
                    lbl = item.find("p")
                    if lbl:
                        lbl.string = "Letters published"
                if fname in facts_map:
                    ps = item.find_all("p")
                    if len(ps) >= 2:
                        ps[1].string = facts_map[fname]

    out_dir = OUTPUT_DIR / "about"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "index.html").write_text(str(soup), encoding="utf-8")


def render_books_grid_html() -> str:
    """Render the interactive Cue 3D Book Carousel Reading Mode + quick-buy shelf index."""
    open_w = 230
    shelf_items: List[str] = []
    cards: List[str] = []
    for idx, bk in enumerate(PUBLISHED_BOOKS):
        sw = int(bk.get("spineW") or 48)
        bh = int(bk.get("h") or 340)
        rot_z = float(bk.get("rotZ") or 0)
        title_str = str(bk["title"])
        author_str = str(bk["author"])
        blurb_str = str(bk["blurb"])
        spread_links = "".join(
            f'<a href="{html_lib.escape(str(lk["url"]))}" target="_blank" rel="noopener noreferrer" '
            f'class="bc-page-link{" is-primary" if lk.get("primary") else ""}">'
            f'<span>{html_lib.escape(str(lk["label"]))}</span><span>\u2197</span></a>'
            for lk in bk["links"]  # type: ignore[index]
        )
        img_url = str(bk.get("img") or "")
        front_cls = "bc-face bc-front has-cover-img" if img_url else "bc-face bc-front"
        front_body = (
            f'<img src="{html_lib.escape(img_url)}" alt="{html_lib.escape(title_str)}" class="bc-cover-img" draggable="false">'
            f'<div class="bc-overlay" style="z-index:2"></div>'
            if img_url
            else f'<div class="bc-overlay"></div>'
            f'<div class="bc-front-vol" style="color:{bk["accent"]}">{html_lib.escape(str(bk["num"]))}</div>'
            f'<div class="bc-front-mid">'
            f'<div class="bc-front-title">{html_lib.escape(str(bk["cover_title"]))}</div>'
            f'<div class="bc-front-sub">{html_lib.escape(str(bk["cover_sub"]))}</div>'
            f'</div>'
            f'<div class="bc-front-author">{html_lib.escape(author_str)}</div>'
        )
        shelf_items.append(
            f'<div class="bc-wrapper" data-spine-w="{sw}" data-rot-z="{rot_z}" data-title="{html_lib.escape(title_str)}">'
            f'<div class="bc-book" style="height:{bh}px">'
            f'<div class="bc-face bc-hinge" style="transform:translateZ({sw / 2}px)">'
            f'<div class="{front_cls}" style="width:{open_w}px;background:{bk["spine_bg"]};color:{bk["spine_ink"]}">'
            f'{front_body}'
            f'</div>'
            f'<div class="bc-face bc-inside" style="width:{open_w}px">'
            f'<p class="bc-inside-quote">\u201c{html_lib.escape(blurb_str)}\u201d</p>'
            f'<div class="bc-inside-mark">{html_lib.escape(str(bk["num"]))} \u00b7 {html_lib.escape(str(bk["language"]))}</div>'
            f'</div>'
            f'</div>'
            f'<div class="bc-face bc-page" style="transform:translateZ({sw / 2 - 1}px)">'
            f'<div class="bc-page-inner">'
            f'<div>'
            f'<div class="bc-page-eyebrow">{html_lib.escape(author_str)}</div>'
            f'<h3 class="bc-page-title">{html_lib.escape(title_str)}</h3>'
            f'<div class="bc-page-rule"></div>'
            f'<p class="bc-page-blurb">{html_lib.escape(blurb_str)}</p>'
            f'</div>'
            f'<div class="bc-page-links">{spread_links}</div>'
            f'</div>'
            f'</div>'
            f'<div class="bc-face bc-back" style="width:{open_w}px;background:{bk["color"]};transform:rotateY(180deg) translateZ({sw / 2}px)"></div>'
            f'<div class="bc-face bc-spine" style="width:{sw}px;left:{-sw / 2}px;background:{bk["color"]}">'
            f'<div class="bc-spine-text" style="color:{bk["textColor"]}">{html_lib.escape(title_str)}</div>'
            f'</div>'
            f'<div class="bc-face bc-pages bc-pages-right" style="width:{sw}px;left:{open_w - sw / 2}px"></div>'
            f'<div class="bc-face bc-pages bc-pages-top" style="height:{sw}px;top:{-sw / 2}px"></div>'
            f'<div class="bc-face bc-pages bc-pages-bottom" style="height:{sw}px;bottom:{-sw / 2}px"></div>'
            f'</div>'
            f'</div>'
        )

        links_html = "".join(
            f'<a href="{html_lib.escape(str(lk["url"]))}" target="_blank" rel="noopener noreferrer" '
            f'class="hidm-book-link{" is-primary" if lk.get("primary") else ""}">'
            f'{html_lib.escape(str(lk["label"]))} \u2197</a>'
            for lk in bk["links"]  # type: ignore[index]
        )
        thumb_html = (
            f'<img src="{html_lib.escape(img_url)}" alt="{html_lib.escape(title_str)}" class="hidm-book-thumb">'
            if img_url
            else ""
        )
        cards.append(
            f'<article class="hidm-book-card" data-bc-jump="{idx}">'
            f'<div>'
            f'<div class="hidm-book-head">'
            f'{thumb_html}'
            f'<div>'
            f'<p class="hidm-book-meta">{html_lib.escape(str(bk["num"]))} \u00b7 {html_lib.escape(author_str)} \u00b7 {html_lib.escape(str(bk["language"]))}</p>'
            f'<h3 class="hidm-book-title">{html_lib.escape(title_str)}</h3>'
            f'</div>'
            f'</div>'
            f'<p class="hidm-book-blurb">{html_lib.escape(blurb_str)}</p>'
            f'</div>'
            f'<div class="hidm-book-links">{links_html}</div>'
            f'</article>'
        )

    stage_html = (
        f'<div class="bc-stage" data-bc-stage="1" data-bc-initial="1" data-reading="false">'
        f'<div class="bc-ambient-orb" aria-hidden="true"></div>'
        f'<div class="bc-spotlight" aria-hidden="true"></div>'
        f'<div class="bc-floor-shadow" aria-hidden="true"></div>'
        f'<div class="bc-tl">Ayaan</div>'
        f'<div class="bc-tr">BOOKS WRITTEN BY ME</div>'
        f'<button type="button" class="bc-close" aria-label="Close book">'
        f'<div class="bc-close-wrap"><span class="bc-line bc-line-1"></span><span class="bc-line bc-line-2"></span></div>'
        f'</button>'
        f'<div class="bc-header">'
        f'<h3 class="bc-title">{html_lib.escape(str(PUBLISHED_BOOKS[1]["title"]))}</h3>'
        f'<p class="bc-hint">Drag shelf, click a spine, or click the front cover to open reading spread</p>'
        f'</div>'
        f'<div class="bc-scene"><div class="bc-track">{"".join(shelf_items)}</div></div>'
        f'<div class="bc-controls">'
        f'<button type="button" class="bc-nav-btn" data-bc-prev="1" aria-label="Previous book">\u2190</button>'
        f'<div class="bc-progress"><div class="bc-progress-bar"></div></div>'
        f'<button type="button" class="bc-nav-btn" data-bc-next="1" aria-label="Next book">\u2192</button>'
        f'</div>'
        f'</div>'
    )
    return f'{stage_html}<div class="hidm-books-index">{"".join(cards)}</div>'


def build_books_page(posts: List[Dict[str, object]], pinned: Dict[str, object]) -> None:
    """Build dedicated /books page ('Books written by Me')."""
    books_ld = {
        "@context": "https://schema.org",
        "@graph": [
            person_schema(),
            {
                "@type": "CollectionPage",
                "@id": f"{SITE_URL}/books#page",
                "url": f"{SITE_URL}/books",
                "name": f"Books written by Me — {AUTHOR_NAME} | {SITE_NAME}",
                "description": (
                    "Published books by Ayaan (MD Aslam): Esho Amar Shohore (এসো আমার শহরে), "
                    "I Was There, But I Was Never Home, and I WILL LOVE YOU AS LONG AS LIFE LETS ME."
                ),
                "hasPart": [
                    {
                        "@type": "Book",
                        "name": str(bk["title"]),
                        "author": {"@type": "Person", "name": str(bk["author"]).replace("by ", "")},
                        "url": str(bk["links"][0]["url"]),  # type: ignore[index]
                    }
                    for bk in PUBLISHED_BOOKS
                ],
            },
        ],
    }
    soup = prepare_shell_soup(
        "about/index.html",
        f"Books written by Me — {AUTHOR_NAME} | {SITE_NAME}",
        "Three published books by Ayaan (MD Aslam): Esho Amar Shohore (এসো আমার শহরে), I Was There, But I Was Never Home, and I WILL LOVE YOU AS LONG AS LIFE LETS ME.",
        canonical_path="/books",
        og_type="website",
        image_path="/images/ava.png",
        keywords="Esho Amar Shohore, এসো আমার শহরে, I Was There But I Was Never Home, I Will Love You As Long As Life Lets Me, Ayaan books, MD Aslam books",
        json_ld=books_ld,
    )
    rebrand_chrome(soup, posts, pinned)

    # Highlight Books as active instead of About on /books
    for a in soup.select("header nav a, aside nav a"):
        href = a.get("href", "")
        if href == "/about":
            if a.has_attr("data-framer-page-link-current"):
                del a["data-framer-page-link-current"]
            for sp in a.find_all("span"):
                if sp.has_attr("style"):
                    sp["style"] = re.sub(r"--framer-text-color:[^;]+", "--framer-text-color:var(--token-m29CqtcFk)", sp["style"])
        elif href == "/books":
            a["data-framer-page-link-current"] = "true"
            for sp in a.find_all("span"):
                if sp.has_attr("style"):
                    sp["style"] = re.sub(r"--framer-text-color:[^;]+", "--framer-text-color:var(--token-sOPqJHfMr, #e8501c)", sp["style"])

    sec = soup.select_one('section[data-framer-name="About"]')
    if sec:
        top_bar = sec.select_one('[data-framer-name="Top Bar"]')
        if top_bar:
            ps = top_bar.find_all("p")
            if len(ps) >= 2:
                ps[0].string = "Published Works"
                ps[1].string = f"03 Books · {AUTHOR_LOCATION}"

        replace_heading_variants(sec, "h1", "Books written by Me.")

        split = sec.select_one("div.framer-1nt4rc")
        facts = sec.select_one('[data-framer-name="Facts"]')
        if facts:
            facts.decompose()

        books_shell = BeautifulSoup(
            f'<div class="hidm-hub-shell">'
            f'<p class="hidm-hub-intro">Long before letters lived online, some stories found their permanence in print. Here are the three books I have published—available across Amazon, Flipkart, and Pothi.</p>'
            f'{render_books_grid_html()}'
            f'</div>',
            "html.parser",
        ).find("div")

        if split and books_shell:
            split.replace_with(books_shell)
        elif books_shell:
            sec.append(books_shell)

    out_dir = OUTPUT_DIR / "books"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "index.html").write_text(str(soup), encoding="utf-8")


def build_signup_page(posts: List[Dict[str, object]], pinned: Dict[str, object]) -> None:
    signup_ld = {
        "@context": "https://schema.org",
        "@type": "WebPage",
        "url": f"{SITE_URL}/sign-up",
        "name": f"Subscribe — {SITE_NAME} by {AUTHOR_NAME}",
        "description": f"Subscribe to {SITE_NAME} by {AUTHOR_NAME} for slow-burn letters and essays.",
        "author": person_schema(),
    }
    soup = prepare_shell_soup(
        "sign-up/index.html",
        f"Subscribe — {SITE_NAME} by {AUTHOR_NAME}",
        f"Subscribe to {SITE_NAME} by {AUTHOR_NAME} ({AUTHOR_LOCATION}) — slow-burn letters, Bengali & English fiction, and philosophical essays.",
        canonical_path="/sign-up",
        og_type="website",
        image_path="/images/ava.png",
        keywords=f"Subscribe {SITE_NAME}, {AUTHOR_NAME} newsletter, {SITE_NAME}",
        json_ld=signup_ld,
    )
    rebrand_chrome(soup, posts, pinned)

    for p in soup.find_all("p"):
        txt = p.get_text(strip=True)
        if "2,140 readers" in txt:
            p.string = f"Free · {len(posts)} letters in the archive"
        elif "Long-form notes on writing in public" in txt:
            p.string = (
                f"Slow-burn letters, Bengali & English fiction, and philosophical essays by {AUTHOR_NAME}. "
                "Written in Kolkata, read quietly."
            )
        elif "Around 1,500 words" in txt:
            p.string = "Thoughtful prose on love, memory, and solitude — never rushed."
        elif "Numbers, tools and drafts" in txt:
            p.string = "Bilingual pieces in English, Bengali, and Hindi straight from my notebook."

    for h1 in soup.find_all("h1"):
        replace_heading_variants(h1.parent, "h1", "Slow-burn letters, straight from my notebook.")

    out_dir = OUTPUT_DIR / "sign-up"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "index.html").write_text(str(soup), encoding="utf-8")


def render_morph_card(rp: Dict[str, object], card_idx: int, search_attr: str = "") -> str:
    """Render an interactive Reading Morph Card for hub grids and Continue Reading sections."""
    rp_slug = html_lib.escape(str(rp["slug"]))
    rp_href = f"/letters/{rp_slug}"
    rp_title = html_lib.escape(str(rp["title"]))
    rp_author = f"by {html_lib.escape(AUTHOR_NAME)}"
    syn_raw = re.sub(r"।(\s*।)+", "।", str(rp.get("excerpt") or rp.get("description") or "")).strip()
    rp_syn = html_lib.escape(syn_raw)
    rp_wc = int(rp.get("word_count") or 0)
    rp_wc_fmt = f"{rp_wc / 1000:.1f}k" if rp_wc >= 1000 else str(rp_wc)
    rp_date_short = html_lib.escape(str(rp.get("date_short") or "").split(",")[0])
    rp_stats = [
        (f"{rp['read_min']} min", "Read Time", False),
        (rp_wc_fmt, "Words", False),
        (f"N° {html_lib.escape(str(rp.get('number') or ''))}", "Letter", False),
        (rp_date_short, "Published", True),
    ]
    cover_main = str(rp["cover"])
    try:
        c_pos = COVER_IMAGES.index(cover_main)
    except ValueError:
        c_pos = card_idx % len(COVER_IMAGES)
    scenes = [
        cover_main,
        COVER_IMAGES[(c_pos + 1) % len(COVER_IMAGES)],
        COVER_IMAGES[(c_pos + 2) % len(COVER_IMAGES)],
    ]
    scenes_html = "".join(
        f'<img class="rmc-slide" src="{html_lib.escape(sc)}" alt="{rp_title if sj == 0 else ""}"'
        f'{" aria-hidden=\"true\"" if sj > 0 else ""} loading="eager" decoding="async" draggable="false">'
        for sj, sc in enumerate(scenes)
    )
    dots_html = "".join(
        f'<button type="button" class="rmc-dot" aria-label="Show scene {sj + 1} of {len(scenes)}"'
        f' aria-current="{"true" if sj == 0 else "false"}"></button>'
        for sj in range(len(scenes))
    )
    ghost_a_stats = "".join(
        '<div style="position:relative">'
        + ('<span class="rmc-gdiv" style="position:absolute;left:0;top:2px;bottom:2px;width:1px"></span>' if si > 0 else "")
        + f'<div class="rmc-gstat"><span class="rmc-gs"><span class="rmc-sv">{sv}</span><span class="rmc-sl">{sl}</span></span></div></div>'
        for si, (sv, sl, _) in enumerate(rp_stats)
    )
    ghost_b_stats = "".join(
        f'<div class="rmc-gstat"><span class="rmc-gs"><span class="rmc-sv">{sv}</span><span class="rmc-sl">{sl}</span></span></div>'
        for sv, sl, rest_only in rp_stats if not rest_only
    )
    live_stats = "".join(
        f'<div class="rmc-live rmc-ink" data-rmc-live-stat="{si}" data-rest-only="{"1" if rest_only else "0"}" style="z-index:2">'
        f'<span class="rmc-inkl"><span class="rmc-sv">{sv}</span><span class="rmc-sl">{sl}</span></span>'
        f'<span class="rmc-inkd" aria-hidden="true"><span class="rmc-sv">{sv}</span><span class="rmc-sl">{sl}</span></span>'
        f'</div>'
        for si, (sv, sl, rest_only) in enumerate(rp_stats)
    )
    dividers_html = "".join(
        f'<div class="rmc-live rmc-div" data-rmc-div="{si}" style="width:1px;z-index:2" aria-hidden="true"></div>'
        for si in range(len(rp_stats) - 1)
    )
    data_search_attr = f' data-search="{search_attr}"' if search_attr else ""
    return (
        f'<div class="rmc-card" tabindex="0" role="group" aria-roledescription="letter card" aria-label="{rp_title}, {rp_author}" data-open="false"{data_search_attr}>'
        f'<div class="rmc-ghost rmc-ghost-a" aria-hidden="true">'
        f'<div class="rmc-head"><div class="rmc-headtxt">'
        f'<span class="rmc-t" style="font-size:21px">{rp_title}</span>'
        f'<span class="rmc-a">{rp_author}</span>'
        f'</div><span class="rmc-gbtn">Read \u2192</span></div>'
        f'<div class="rmc-gstats">{ghost_a_stats}</div>'
        f'</div>'
        f'<div class="rmc-ghost rmc-ghost-b" aria-hidden="true">'
        f'<div class="rmc-gframe"></div>'
        f'<div class="rmc-body">'
        f'<span class="rmc-t" style="font-size:24px">{rp_title}</span>'
        f'<span class="rmc-a">{rp_author}</span>'
        f'<p class="rmc-syn">{rp_syn}</p>'
        f'<div class="rmc-foot"><div class="rmc-gstats">{ghost_b_stats}</div><span class="rmc-gbtn">Read \u2192</span></div>'
        f'</div></div>'
        f'<div class="rmc-frame">'
        f'{scenes_html}'
        f'<div class="rmc-scrim"></div>'
        f'<div class="rmc-ctl" style="opacity:0">'
        f'<button type="button" class="rmc-arrow" data-rmc-prev style="left:10px" aria-label="Previous scene">'
        f'<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M10 3.5 5.5 8l4.5 4.5"></path></svg>'
        f'</button>'
        f'<button type="button" class="rmc-arrow" data-rmc-next style="right:10px" aria-label="Next scene">'
        f'<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M6 3.5 10.5 8 6 12.5"></path></svg>'
        f'</button>'
        f'<div class="rmc-dots">{dots_html}</div>'
        f'</div></div>'
        f'<div class="rmc-live rmc-ink" data-rmc-live="title" style="z-index:2">'
        f'<span class="rmc-inkl"><span class="rmc-t" style="font-size:inherit">{rp_title}</span></span>'
        f'<span class="rmc-inkd" aria-hidden="true"><span class="rmc-t" style="font-size:inherit">{rp_title}</span></span>'
        f'</div>'
        f'<div class="rmc-live rmc-ink" data-rmc-live="author" style="z-index:2">'
        f'<span class="rmc-inkl"><span class="rmc-a" style="margin-top:0">{rp_author}</span></span>'
        f'<span class="rmc-inkd" aria-hidden="true"><span class="rmc-a" style="margin-top:0">{rp_author}</span></span>'
        f'</div>'
        f'<p class="rmc-live rmc-syn" style="opacity:0;z-index:1">{rp_syn}</p>'
        f'{live_stats}{dividers_html}'
        f'<div class="rmc-btnshadow" aria-hidden="true"></div>'
        f'<a class="rmc-btn" href="{rp_href}">'
        f'<span class="rmc-glass"></span>'
        f'<span class="rmc-solid"></span>'
        f'<span class="rmc-bl rmc-bl-l">Read \u2192</span>'
        f'<span class="rmc-bl rmc-bl-d" aria-hidden="true">Read \u2192</span>'
        f'</a></div>'
    )


def build_hub_pages(posts: List[Dict[str, object]], pinned: Dict[str, object]) -> None:
    """Build indexable /letters, /archive, and /topics/<slug> collection hub pages for SEO & navigation."""
    all_specs = [
        {
            "out_dir": OUTPUT_DIR / "letters",
            "canonical_path": "/letters",
            "top_left": "Letters & Archive",
            "title": f"All Letters, Bengali Stories & Essays — {AUTHOR_NAME} | {SITE_NAME}",
            "h1": f"All {len(posts)} Letters, Bengali Stories & Essays",
            "lang": "en",
            "description": (
                f"Complete archive of {len(posts)} Bengali love stories, heartbreak soliloquies, Hindi/Urdu prose, "
                f"and philosophical essays on love by {AUTHOR_NAME} ({AUTHOR_LOCATION})."
            ),
            "intro": (
                "Welcome to the complete archive of Heart in Draft Mode. Here every letter, Bengali short story, "
                "Moner Maya chapter, Hinglish shayari, and philosophical essay on love and loneliness lives in one "
                "chronological library: explore by topic below or browse every piece newest first."
            ),
            "keywords": f"Heart in Draft Mode letters, bengali golpo, premer golpo, Ayaan blog archive, {AUTHOR_NAME}, মনের মায়া",
            "hub_posts": posts,
            "active_path": "/letters",
        },
        {
            "out_dir": OUTPUT_DIR / "archive",
            "canonical_path": "/letters",
            "top_left": "Letters & Archive",
            "title": f"All Letters, Bengali Stories & Essays — {AUTHOR_NAME} | {SITE_NAME}",
            "h1": f"All {len(posts)} Letters, Bengali Stories & Essays",
            "lang": "en",
            "description": (
                f"Complete archive of {len(posts)} Bengali love stories, heartbreak soliloquies, Hindi/Urdu prose, "
                f"and philosophical essays on love by {AUTHOR_NAME} ({AUTHOR_LOCATION})."
            ),
            "intro": (
                "Welcome to the complete archive of Heart in Draft Mode. Here every letter, Bengali short story, "
                "Moner Maya chapter, Hinglish shayari, and philosophical essay on love and loneliness lives in one "
                "chronological library: explore by topic below or browse every piece newest first."
            ),
            "keywords": f"Heart in Draft Mode archive, bengali golpo, premer golpo, Ayaan blog, {AUTHOR_NAME}",
            "hub_posts": posts,
            "active_path": "/letters",
        },
    ]

    for hub in TOPIC_HUBS:
        h_posts = [p for p in posts if hub in hubs_for_post(p)]
        all_specs.append(
            {
                "out_dir": OUTPUT_DIR / "topics" / str(hub["slug"]),
                "canonical_path": str(hub["path"]),
                "top_left": "Topic Collection",
                "title": str(hub["title"]),
                "h1": str(hub["h1"]),
                "lang": str(hub["lang"]),
                "description": str(hub["description"]),
                "intro": str(hub["intro"]),
                "keywords": str(hub["keywords"]),
                "hub_posts": h_posts,
                "active_path": str(hub["path"]),
            }
        )

    tag_groups = build_tag_groups(posts)
    for tg in tag_groups:
        t_posts = tg["posts"]
        t_label = str(tg["tag"])
        t_lang = str(tg["lang"])
        all_specs.append(
            {
                "out_dir": OUTPUT_DIR / "tags" / str(tg["slug"]),
                "canonical_path": str(tg["path"]),
                "top_left": "Tag Archive",
                "title": f"{t_label} — বাংলা ও ইংরেজি ব্লগ | {SITE_NAME} by {AUTHOR_NAME}" if t_lang == "bn" else f"{t_label} — Bengali Blog Tag | {SITE_NAME} by {AUTHOR_NAME}",
                "h1": f"#{t_label} ({len(t_posts)})",
                "lang": t_lang,
                "description": f"Read all {len(t_posts)} letters, Bengali stories, and essays tagged #{t_label} on {SITE_NAME} by {AUTHOR_NAME} in Kolkata.",
                "intro": f"A curated collection of {len(t_posts)} letters, Bengali stories, and personal essays exploring #{t_label} across Heart in Draft Mode.",
                "keywords": f"{t_label}, {SITE_NAME}, Bengali Blog, Bangla Blog, {AUTHOR_NAME}, aareeray",
                "hub_posts": t_posts,
                "active_path": str(tg["path"]),
            }
        )

    for spec in all_specs:
        hub_posts = spec["hub_posts"]
        canon = str(spec["canonical_path"])
        canon_url = f"{SITE_URL}{canon}"
        collection_ld = {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "CollectionPage",
                    "@id": f"{canon_url}#collection",
                    "url": canon_url,
                    "name": str(spec["h1"]),
                    "description": str(spec["description"]),
                    "inLanguage": str(spec["lang"]),
                    "isPartOf": {"@id": f"{SITE_URL}/#website"},
                    "author": person_schema(),
                    "mainEntity": {
                        "@type": "ItemList",
                        "numberOfItems": len(hub_posts),
                        "itemListElement": [
                            {
                                "@type": "ListItem",
                                "position": i + 1,
                                "url": f"{SITE_URL}/letters/{p['slug']}",
                                "name": str(p["title"]),
                            }
                            for i, p in enumerate(hub_posts)
                        ],
                    },
                },
                {
                    "@type": "BreadcrumbList",
                    "itemListElement": [
                        {"@type": "ListItem", "position": 1, "name": SITE_NAME, "item": f"{SITE_URL}/"},
                        {"@type": "ListItem", "position": 2, "name": "Letters", "item": f"{SITE_URL}/letters"},
                        *(
                            [{"@type": "ListItem", "position": 3, "name": str(spec["h1"]), "item": canon_url}]
                            if canon != "/letters"
                            else []
                        ),
                    ],
                },
            ],
        }

        soup = prepare_shell_soup(
            "about/index.html",
            str(spec["title"]),
            str(spec["description"]),
            canonical_path=canon,
            og_type="website",
            image_path=str(hub_posts[0]["cover"]) if hub_posts else "/images/ava.png",
            keywords=str(spec["keywords"]),
            json_ld=collection_ld,
            lang=str(spec["lang"]),
        )
        rebrand_chrome(soup, posts, pinned)

        # Highlight Letters as active instead of About on /letters, /archive, and /topics/*
        for a in soup.select("header nav a, aside nav a"):
            href = a.get("href", "")
            if href == "/about":
                if a.has_attr("data-framer-page-link-current"):
                    del a["data-framer-page-link-current"]
                for sp in a.find_all("span"):
                    if sp.has_attr("style"):
                        sp["style"] = re.sub(r"--framer-text-color:[^;]+", "--framer-text-color:var(--token-m29CqtcFk)", sp["style"])
            elif href == "/letters":
                a["data-framer-page-link-current"] = "true"
                for sp in a.find_all("span"):
                    if sp.has_attr("style"):
                        sp["style"] = re.sub(r"--framer-text-color:[^;]+", "--framer-text-color:var(--token-sOPqJHfMr, #e8501c)", sp["style"])

        sec = soup.select_one('section[data-framer-name="About"]')
        if sec:
            top_bar = sec.select_one('[data-framer-name="Top Bar"]')
            if top_bar:
                ps = top_bar.find_all("p")
                if len(ps) >= 2:
                    ps[0].string = str(spec["top_left"])
                    ps[1].string = f"{len(hub_posts)} pieces · {AUTHOR_LOCATION}"

            replace_heading_variants(sec, "h1", str(spec["h1"]))

            split = sec.select_one("div.framer-1nt4rc")
            facts = sec.select_one('[data-framer-name="Facts"]')
            if facts:
                facts.decompose()

            pills_html = [
                f'<a href="/letters" class="hidm-hub-pill{" is-active" if spec["active_path"] == "/letters" else ""}">All Letters ({len(posts)})</a>'
            ]
            for h in TOPIC_HUBS:
                is_act = " is-active" if spec["active_path"] == h["path"] else ""
                cnt = sum(1 for p in posts if h in hubs_for_post(p))
                pills_html.append(
                    f'<a href="{html_lib.escape(str(h["path"]))}" class="hidm-hub-pill{is_act}">{html_lib.escape(str(h["label"]))} ({cnt})</a>'
                )

            tag_chips_html = []
            for tg in tag_groups:
                is_t_act = " is-active" if spec["active_path"] == tg["path"] else ""
                tag_chips_html.append(
                    f'<a href="{html_lib.escape(str(tg["path"]))}" class="hidm-hub-pill{is_t_act}">#{html_lib.escape(str(tg["tag"]))} ({len(tg["posts"])})</a>'
                )

            cards_html = []
            for p_idx, p in enumerate(hub_posts):
                excerpt_clean = re.sub(r"।(\s*।)+", "।", str(p["excerpt"])).strip()
                tags_joined = " ".join(str(t) for t in (p.get("tags") or []))
                search_attr = html_lib.escape(f"{p['title']} {str(p['slug']).replace('-', ' ')} {tags_joined} {excerpt_clean} {AUTHOR_NAME}")
                cards_html.append(render_morph_card(p, p_idx, search_attr=search_attr))

            search_html = (
                f'<div class="hidm-archive-search">'
                f'<input id="hidm-archive-filter" type="search" placeholder="Search letters, tags, Bengali / English titles (typos OK)…" aria-label="Search letters">'
                f'<span id="hidm-archive-count" class="hidm-archive-search-count">{len(hub_posts)} of {len(hub_posts)}</span>'
                f'</div>'
            )

            hub_shell = BeautifulSoup(
                f'<div class="hidm-hub-shell">'
                f'<p class="hidm-hub-intro">{html_lib.escape(str(spec["intro"]))}</p>'
                f'<div class="hidm-hub-pills" aria-label="Topic collections">{"".join(pills_html)}</div>'
                f'<div class="hidm-hub-pills" aria-label="Browse by tags" style="margin-top:10px;opacity:0.92">{"".join(tag_chips_html)}</div>'
                f'{search_html}'
                f'<div class="hidm-hub-grid">{"".join(cards_html)}</div>'
                f'</div>',
                "html.parser",
            ).find("div")

            if split and hub_shell:
                split.replace_with(hub_shell)
            elif hub_shell:
                sec.append(hub_shell)

        out_dir: Path = spec["out_dir"]  # type: ignore[assignment]
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "index.html").write_text(str(soup), encoding="utf-8")


def build_letter_pages(posts: List[Dict[str, object]], pinned: Dict[str, object]) -> None:
    letters_dir = OUTPUT_DIR / "letters"
    letters_dir.mkdir(parents=True, exist_ok=True)
    valid_tag_paths = {str(tg["tag"]): str(tg["path"]) for tg in build_tag_groups(posts)}

    for idx, post in enumerate(posts):
        post_url = f"{SITE_URL}/letters/{post['slug']}"
        og_img_path = str(post.get("og_cover") or post["cover"])
        cover_abs = f"{SITE_URL}{og_img_path.split('?')[0]}"
        tags_list = [str(t) for t in post["tags"]] if isinstance(post["tags"], list) else []
        post_hubs = hubs_for_post(post)
        primary_hub = post_hubs[0]
        post_lang = str(post.get("lang") or "en")
        kw_str = ", ".join([AUTHOR_NAME, SITE_NAME, "Heart in Draft Mode", "Bengali Blog", "Bangla Blog"] + tags_list + [str(h["label"]) for h in post_hubs])
        page_title = (
            f"{post['title']} — বাংলা গল্প ও অনুভূতি | {AUTHOR_NAME}"
            if post_lang == "bn"
            else f"{post['title']} — {AUTHOR_NAME} | {SITE_NAME}"
        )
        faq_q1 = f"What is \"{post['title']}\" about?"
        faq_a1 = str(post["description"])
        faq_q2 = (
            f"Who wrote \"{post['title']}\" and where can I read more Bangla golpo like this?"
            if post_lang == "bn"
            else f"Who wrote \"{post['title']}\" and which series does it belong to?"
        )
        faq_a2 = (
            f"\"{post['title']}\" is written by {AUTHOR_NAME} (Ayaan Aslam, aareeray) from {AUTHOR_LOCATION} on {SITE_NAME} ({SITE_URL}). "
            f"It belongs to the {primary_hub['label']} collection alongside {len(posts)} letters, Bengali love stories (বাংলা প্রেমের গল্প), and essays."
        )
        post_ld = {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "BlogPosting",
                    "@id": f"{post_url}#article",
                    "mainEntityOfPage": {"@type": "WebPage", "@id": post_url},
                    "headline": str(post["title"]),
                    "description": str(post["description"]),
                    "image": [cover_abs],
                    "datePublished": str(post["date"]),
                    "dateModified": str(post["date"]),
                    "wordCount": int(post["word_count"]),
                    "inLanguage": post_lang,
                    "keywords": tags_list,
                    "articleSection": str(post["category"]),
                    "author": person_schema(),
                    "publisher": {
                        "@type": "Person",
                        "name": AUTHOR_NAME,
                        "url": f"{SITE_URL}/",
                    },
                    "url": post_url,
                },
                {
                    "@type": "BreadcrumbList",
                    "itemListElement": [
                        {"@type": "ListItem", "position": 1, "name": SITE_NAME, "item": f"{SITE_URL}/"},
                        {"@type": "ListItem", "position": 2, "name": "Letters", "item": f"{SITE_URL}/letters"},
                        {"@type": "ListItem", "position": 3, "name": str(primary_hub["label"]), "item": f"{SITE_URL}{primary_hub['path']}"},
                        {"@type": "ListItem", "position": 4, "name": str(post["title"]), "item": post_url},
                    ],
                },
                {
                    "@type": "FAQPage",
                    "mainEntity": [
                        {
                            "@type": "Question",
                            "name": faq_q1,
                            "acceptedAnswer": {"@type": "Answer", "text": faq_a1},
                        },
                        {
                            "@type": "Question",
                            "name": faq_q2,
                            "acceptedAnswer": {"@type": "Answer", "text": faq_a2},
                        },
                    ],
                },
            ],
        }
        extra_meta = [
            ("property", "og:image:width", "1200"),
            ("property", "og:image:height", "630"),
            ("property", "article:published_time", str(post["date"])),
            ("property", "article:author", AUTHOR_NAME),
            ("property", "article:section", str(post["category"])),
        ] + [("property", "article:tag", t) for t in tags_list[:8]]

        soup = prepare_shell_soup(
            "letters/writing-in-public/index.html",
            page_title,
            str(post["description"]),
            canonical_path=f"/letters/{post['slug']}",
            og_type="article",
            image_path=og_img_path,
            keywords=kw_str,
            json_ld=post_ld,
            extra_meta=extra_meta,
            lang=post_lang,
        )
        rebrand_chrome(soup, posts, pinned)

        article = soup.select_one('article[data-framer-name="Article"]')
        if article:
            # Top meta (Category, Date, Read time)
            meta = article.select_one('[data-framer-name="Meta"]')
            if meta:
                ps = meta.find_all("p")
                vals = [str(post["category"]), str(post["date_long"]), f"{post['read_min']} min read"]
                for p, val in zip(ps, vals):
                    p.string = val

            # H1 Title
            h1 = article.find("h1")
            if h1:
                h1.string = str(post["title"])

            # Lede / Excerpt + Byline
            lede = article.select_one('[data-framer-name="Lede"]')
            if lede:
                h3_lede = lede.find("h3")
                if h3_lede and not h3_lede.find_parent(attrs={"data-framer-name": "Byline"}):
                    h3_lede.string = str(post["excerpt"])
                byline = lede.select_one('[data-framer-name="Byline"] h3')
                if byline:
                    byline.string = AUTHOR_NAME

            # Cover image (set high LCP fetchpriority)
            cover_img = article.select_one('[data-framer-name="Cover"] img')
            if cover_img:
                cover_img["src"] = str(post["cover"])
                cover_img["alt"] = str(post["title"])
                cover_img["fetchpriority"] = "high"
                cover_img["decoding"] = "sync"
                if cover_img.has_attr("srcset"):
                    del cover_img["srcset"]

            # Body
            body_div = article.select_one('div[data-framer-name="Body"]')
            if body_div:
                body_div.clear()
                frag = BeautifulSoup(str(post["body_html"]), "html.parser")
                for child in list(frag.contents):
                    body_div.append(child)

                post_url = f"{SITE_URL}/letters/{post['slug']}"
                share_text = f"{post['title']} | Heart in Draft Mode"
                wa_href = f"https://wa.me/?text={urllib.parse.quote(share_text + chr(10) + post_url)}"
                x_href = (
                    "https://twitter.com/intent/tweet?text="
                    + urllib.parse.quote(f"{post['title']} | Heart in Draft Mode by @aareeray")
                    + "&url="
                    + urllib.parse.quote(post_url)
                )
                share_bar = soup.new_tag("div", attrs={"class": "hidm-share-bar", "aria-label": "Share this letter"})
                s_lbl = soup.new_tag("span", attrs={"class": "hidm-share-label"})
                s_lbl.string = "Share this letter:"
                share_bar.append(s_lbl)
                copy_btn = soup.new_tag(
                    "button",
                    attrs={
                        "type": "button",
                        "class": "hidm-share-btn",
                        "data-hidm-copy-url": post_url,
                        "aria-label": "Copy link to this letter",
                    },
                )
                copy_btn.string = "Copy Link"
                share_bar.append(copy_btn)
                wa_a = soup.new_tag(
                    "a",
                    attrs={
                        "href": wa_href,
                        "class": "hidm-share-btn",
                        "target": "_blank",
                        "rel": "noopener noreferrer",
                    },
                )
                wa_a.string = "Share on WhatsApp"
                share_bar.append(wa_a)
                x_a = soup.new_tag(
                    "a",
                    attrs={
                        "href": x_href,
                        "class": "hidm-share-btn",
                        "target": "_blank",
                        "rel": "noopener noreferrer",
                    },
                )
                x_a.string = "Share on X"
                share_bar.append(x_a)
                body_div.append(share_bar)

                topics_bar = soup.new_tag("div", attrs={"class": "hidm-post-topics", "aria-label": "Related collections"})
                t_lbl = soup.new_tag("span", attrs={"class": "hidm-post-topics-label"})
                t_lbl.string = "Explore Topic:"
                topics_bar.append(t_lbl)
                for h in post_hubs:
                    ha = soup.new_tag("a", attrs={"href": str(h["path"]), "class": "hidm-hub-pill"})
                    ha.string = str(h["label"])
                    topics_bar.append(ha)
                for t in tags_list:
                    if t in valid_tag_paths:
                        ta = soup.new_tag("a", attrs={"href": valid_tag_paths[t], "class": "hidm-hub-pill"})
                        ta.string = f"#{t}"
                        topics_bar.append(ta)
                all_a = soup.new_tag("a", attrs={"href": "/letters", "class": "hidm-hub-pill"})
                all_a.string = f"All {len(posts)} Letters →"
                topics_bar.append(all_a)
                body_div.append(topics_bar)

                # Moner Maya Series navigation chain (when applicable)
                if str(post["slug"]) in MONER_MAYA_SERIES:
                    pos = MONER_MAYA_SERIES.index(str(post["slug"]))
                    by_slug = {str(x["slug"]): x for x in posts}
                    prev_ep = by_slug.get(MONER_MAYA_SERIES[pos - 1]) if pos > 0 else None
                    next_ep = by_slug.get(MONER_MAYA_SERIES[pos + 1]) if pos + 1 < len(MONER_MAYA_SERIES) else None
                    series_links_html = []
                    if prev_ep:
                        series_links_html.append(
                            f'<a class="hidm-hub-pill" href="/letters/{html_lib.escape(str(prev_ep["slug"]))}">← Prev Episode: {html_lib.escape(str(prev_ep["title"]))}</a>'
                        )
                    if next_ep:
                        series_links_html.append(
                            f'<a class="hidm-hub-pill is-active" href="/letters/{html_lib.escape(str(next_ep["slug"]))}">Next Episode: {html_lib.escape(str(next_ep["title"]))} →</a>'
                        )
                    series_links_html.append('<a class="hidm-hub-pill" href="/topics/moner-maya">Full Moner Maya Series (8 Parts)</a>')
                    series_node = BeautifulSoup(
                        f'<div class="hidm-series-box">'
                        f'<div class="hidm-series-kicker">মনের মায়া সিরিজ · Part {pos + 1} of {len(MONER_MAYA_SERIES)}</div>'
                        f'<div class="hidm-series-title">Moner Maya &amp; Tilottama Series Reading Order</div>'
                        f'<div class="hidm-series-links">{"".join(series_links_html)}</div>'
                        f'</div>',
                        "html.parser",
                    ).find("div")
                    if series_node:
                        body_div.append(series_node)

                # Visible Banglish + Bengali Synopsis & FAQ card
                tags_joined_clean = ", ".join(tags_list[:5]) if tags_list else str(post["category"])
                synopsis_copy = (
                    f"গল্প পরিচিতি: '{post['title']}' by {AUTHOR_NAME} ({AUTHOR_LOCATION}) · {post['read_min']} min read in "
                    f"{primary_hub['label']} (Bangla Blog / বাংলা গল্প · {tags_joined_clean})."
                )
                faq_node = BeautifulSoup(
                    f'<div class="hidm-story-faq">'
                    f'<div class="hidm-story-faq-title">Story Synopsis &amp; Reader Notes · গল্প পরিচিতি</div>'
                    f'<p>{html_lib.escape(synopsis_copy)}</p>'
                    f'<details><summary>{html_lib.escape(faq_q1)}</summary><p>{html_lib.escape(faq_a1)}</p></details>'
                    f'<details><summary>{html_lib.escape(faq_q2)}</summary><p>{html_lib.escape(faq_a2)}</p></details>'
                    f'</div>',
                    "html.parser",
                ).find("div")
                if faq_node:
                    body_div.append(faq_node)

                # 4 Related Stories cards rendered as interactive Reading Morph Cards
                rel_posts = related_posts_for(post, posts, limit=4)
                if rel_posts:
                    rel_cards = [render_morph_card(rp, r_idx) for r_idx, rp in enumerate(rel_posts)]
                    rel_node = BeautifulSoup(
                        f'<section class="hidm-related-section" aria-label="Related letters and stories">'
                        f'<h3 class="hidm-related-heading">Continue Reading · আরও পড়ুন</h3>'
                        f'<div class="hidm-related-grid">{"".join(rel_cards)}</div>'
                        f'</section>',
                        "html.parser",
                    ).find("section")
                    if rel_node:
                        body_div.append(rel_node)

            # Sign-off
            signoff = article.select_one('[data-framer-name="Sign-off"]')
            if signoff:
                for h2 in signoff.find_all("h2"):
                    h2.string = AUTHOR_NAME

            # Prev / Next links
            prev_next = article.select_one('[data-framer-name="Prev Next"]')
            if prev_next:
                prev_post = posts[idx - 1] if idx > 0 else None
                next_post = posts[idx + 1] if idx + 1 < len(posts) else None
                next_link = prev_next.select_one('a[data-framer-name="Next letter →"]')

                # Build clean prev + next using existing next_link style
                if next_link:
                    tpl_html = str(next_link)
                    prev_next.clear()
                    if prev_post:
                        p_a = BeautifulSoup(tpl_html, "html.parser").find("a")
                        p_a["href"] = f"/letters/{prev_post['slug']}"
                        p_a["data-framer-name"] = "← Previous letter"
                        p_lbl = p_a.find("p")
                        if p_lbl:
                            p_lbl["style"] = "--framer-text-alignment:left;--framer-text-color:var(--token-HSIX_QD4O)"
                            sp = p_lbl.find("span")
                            if sp:
                                sp.string = "← Previous letter"
                        p_h3 = p_a.find("h3")
                        if p_h3:
                            p_h3["style"] = "--framer-text-alignment:left"
                            p_h3.string = str(prev_post["title"])
                        prev_next.append(p_a)

                    if next_post:
                        n_a = BeautifulSoup(tpl_html, "html.parser").find("a")
                        n_a["href"] = f"/letters/{next_post['slug']}"
                        n_a["data-framer-name"] = "Next letter →"
                        n_lbl = n_a.find("p")
                        if n_lbl:
                            sp = n_lbl.find("span")
                            if sp:
                                sp.string = "Next letter →"
                        n_h3 = n_a.find("h3")
                        if n_h3:
                            n_h3.string = str(next_post["title"])
                        prev_next.append(n_a)

        dest_dir = letters_dir / str(post["slug"])
        dest_dir.mkdir(parents=True, exist_ok=True)
        (dest_dir / "index.html").write_text(str(soup), encoding="utf-8")


def write_seo_files(posts: List[Dict[str, object]]) -> None:
    """Generate sitemap.xml, opensearch.xml, robots.txt, and RSS feed.xml for search engine indexing."""
    latest_date = str(posts[0]["date"]) if posts else "2026-06-27"

    # 1. sitemap.xml (W3C Sitemap + Google Image Sitemap + xhtml alternate)
    url_entries = [
        f"""  <url>
    <loc>{SITE_URL}/</loc>
    <lastmod>{latest_date}</lastmod>
    <changefreq>daily</changefreq>
    <priority>1.0</priority>
    <xhtml:link rel="alternate" hreflang="en" href="{SITE_URL}/"/>
    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE_URL}/"/>
    <image:image>
      <image:loc>{SITE_URL}/images/ava.png</image:loc>
      <image:title>{SITE_NAME} — {AUTHOR_NAME} (aareeray)</image:title>
      <image:caption>{SITE_NAME} by {AUTHOR_NAME} (aareeray, Ayaan Aslam) in {AUTHOR_LOCATION}</image:caption>
    </image:image>
  </url>""",
        f"""  <url>
    <loc>{SITE_URL}/about</loc>
    <lastmod>{latest_date}</lastmod>
    <changefreq>monthly</changefreq>
    <priority>0.9</priority>
    <xhtml:link rel="alternate" hreflang="en" href="{SITE_URL}/about"/>
    <image:image>
      <image:loc>{SITE_URL}/images/ava.png</image:loc>
      <image:title>About {AUTHOR_NAME} — {SITE_NAME}</image:title>
      <image:caption>{AUTHOR_NAME} (Ayan, Ayaan Aslam, aareeray) — Writer and developer in {AUTHOR_LOCATION}</image:caption>
    </image:image>
  </url>""",
        f"""  <url>
    <loc>{SITE_URL}/sign-up</loc>
    <lastmod>{latest_date}</lastmod>
    <changefreq>monthly</changefreq>
    <priority>0.7</priority>
  </url>""",
        f"""  <url>
    <loc>{SITE_URL}/letters</loc>
    <lastmod>{latest_date}</lastmod>
    <changefreq>daily</changefreq>
    <priority>0.95</priority>
    <xhtml:link rel="alternate" hreflang="en" href="{SITE_URL}/letters"/>
  </url>""",
        *[
            f"""  <url>
    <loc>{SITE_URL}{hub['path']}</loc>
    <lastmod>{latest_date}</lastmod>
    <changefreq>weekly</changefreq>
    <priority>0.9</priority>
    <xhtml:link rel="alternate" hreflang="{hub['lang']}" href="{SITE_URL}{hub['path']}"/>
  </url>"""
            for hub in TOPIC_HUBS
        ],
        *[
            f"""  <url>
    <loc>{SITE_URL}{tg['path']}</loc>
    <lastmod>{latest_date}</lastmod>
    <changefreq>weekly</changefreq>
    <priority>0.75</priority>
    <xhtml:link rel="alternate" hreflang="{tg['lang']}" href="{SITE_URL}{tg['path']}"/>
  </url>"""
            for tg in build_tag_groups(posts)
        ],
        f"""  <url>
    <loc>{SITE_URL}/en</loc>
    <lastmod>{latest_date}</lastmod>
    <changefreq>weekly</changefreq>
    <priority>0.9</priority>
    <xhtml:link rel="alternate" hreflang="en" href="{SITE_URL}/"/>
  </url>""",
        f"""  <url>
    <loc>{SITE_URL}/books</loc>
    <lastmod>{latest_date}</lastmod>
    <changefreq>monthly</changefreq>
    <priority>0.9</priority>
    <xhtml:link rel="alternate" hreflang="en" href="{SITE_URL}/books"/>
  </url>""",
        f"""  <url>
    <loc>{SITE_URL}/en/about</loc>
    <lastmod>{latest_date}</lastmod>
    <changefreq>monthly</changefreq>
    <priority>0.8</priority>
    <xhtml:link rel="alternate" hreflang="en" href="{SITE_URL}/about"/>
  </url>""",
        f"""  <url>
    <loc>{SITE_URL}/en/sign-up</loc>
    <lastmod>{latest_date}</lastmod>
    <changefreq>monthly</changefreq>
    <priority>0.6</priority>
    <xhtml:link rel="alternate" hreflang="en" href="{SITE_URL}/sign-up"/>
  </url>""",
    ]

    for p in posts:
        og_p = str(p.get("og_cover") or p["cover"])
        cover_abs = f"{SITE_URL}{og_p.split('?')[0]}"
        title_esc = html_lib.escape(str(p["title"]))
        tags_str = ", ".join(str(t) for t in (p["tags"] or []))
        caption_esc = html_lib.escape(f"{p['title']} — {AUTHOR_NAME} ({SITE_NAME}) · {tags_str}")
        post_url = f"{SITE_URL}/letters/{p['slug']}"
        url_entries.append(
            f"""  <url>
    <loc>{post_url}</loc>
    <lastmod>{p['date']}</lastmod>
    <changefreq>monthly</changefreq>
    <priority>0.8</priority>
    <xhtml:link rel="alternate" hreflang="{p.get('lang', 'en')}" href="{post_url}"/>
    <image:image>
      <image:loc>{html_lib.escape(cover_abs)}</image:loc>
      <image:title>{title_esc}</image:title>
      <image:caption>{caption_esc}</image:caption>
    </image:image>
  </url>"""
        )

    sitemap_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"\n'
        '        xmlns:xhtml="http://www.w3.org/1999/xhtml"\n'
        '        xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n'
        + "\n".join(url_entries)
        + "\n</urlset>\n"
    )
    (OUTPUT_DIR / "sitemap.xml").write_text(sitemap_xml, encoding="utf-8")

    # 2. opensearch.xml (search engine discovery)
    opensearch_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<OpenSearchDescription xmlns="http://a9.com/-/spec/opensearch/1.1/">
  <ShortName>{SITE_NAME}</ShortName>
  <Description>Search Bangla Blog (বাংলা ব্লগ), Premer Golpo, Bengali stories, and essays by {AUTHOR_NAME} on {SITE_NAME}.</Description>
  <Tags>Bengali Blog Bangla Blog বাংলা ব্লগ Premer Golpo Romantic Golpo Ayaan Heart in Draft Mode Kolkata</Tags>
  <Contact>{AUTHOR_EMAIL}</Contact>
  <Url type="text/html" template="{SITE_URL}/?q={{searchTerms}}#archive"/>
  <Image height="64" width="64" type="image/png">{SITE_URL}/images/ava.png</Image>
  <InputEncoding>UTF-8</InputEncoding>
  <OutputEncoding>UTF-8</OutputEncoding>
</OpenSearchDescription>
"""
    (OUTPUT_DIR / "opensearch.xml").write_text(opensearch_xml, encoding="utf-8")

    # 3. robots.txt
    robots_txt = (
        "# robots.txt for Heart in Draft Mode — Ayaan\n"
        "User-agent: *\n"
        "Allow: /\n"
        "\n"
        f"Sitemap: {SITE_URL}/sitemap.xml\n"
    )
    (OUTPUT_DIR / "robots.txt").write_text(robots_txt, encoding="utf-8")

    # 3b. IndexNow key file (instant Bing / DuckDuckGo / Yandex indexing)
    (OUTPUT_DIR / f"{INDEXNOW_KEY}.txt").write_text(INDEXNOW_KEY, encoding="utf-8")

    # 3. feed.xml (RSS 2.0)
    rss_items = []
    for p in posts:
        try:
            pub_dt = datetime.strptime(str(p["date"])[:10], "%Y-%m-%d").strftime("%a, %d %b %Y 12:00:00 GMT")
        except Exception:
            pub_dt = "Sat, 27 Jun 2026 12:00:00 GMT"
        post_link = f"{SITE_URL}/letters/{p['slug']}"
        cats = "".join(f"<category>{html_lib.escape(str(t))}</category>" for t in (p["tags"] or []))
        rss_items.append(
            f"""    <item>
      <title>{html_lib.escape(str(p['title']))}</title>
      <link>{post_link}</link>
      <guid isPermaLink="true">{post_link}</guid>
      <pubDate>{pub_dt}</pubDate>
      <author>{AUTHOR_EMAIL} ({AUTHOR_NAME})</author>
      <description>{html_lib.escape(str(p['description']))}</description>
      {cats}
    </item>"""
        )

    feed_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>{SITE_NAME} — {AUTHOR_NAME}</title>
    <link>{SITE_URL}/</link>
    <description>An Analogue Heartbeat in a Binary World. Slow-burn letters, Bengali &amp; English fiction, and philosophical essays by {AUTHOR_NAME} ({AUTHOR_LOCATION}).</description>
    <language>en-us</language>
    <atom:link href="{SITE_URL}/feed.xml" rel="self" type="application/rss+xml"/>
{chr(10).join(rss_items)}
  </channel>
</rss>
"""
    (OUTPUT_DIR / "feed.xml").write_text(feed_xml, encoding="utf-8")


def main() -> None:
    copy_base_assets()
    write_runtime_assets()

    print("[2/4] Extracting all blog posts from Heart in Draft Mode source...")
    posts = load_all_posts()
    print(f"  Extracted {len(posts)} posts.")

    # Export clean extracted JSON catalog
    export_json = [
        {k: v for k, v in p.items() if k != "body_html"}
        for p in posts
    ]
    (OUTPUT_DIR / "posts.json").write_text(
        json.dumps(export_json, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    pinned = next((p for p in posts if p["slug"] == "a-moment-or-life"), posts[0])

    print("[3/4] Generating Home, About, Books, Sign-up, and all 23 Letter pages + SEO files...")
    build_home_page(posts, pinned)
    build_about_page(posts, pinned)
    build_books_page(posts, pinned)
    build_signup_page(posts, pinned)
    build_hub_pages(posts, pinned)
    build_letter_pages(posts, pinned)
    write_seo_files(posts)

    print(f"[4/4] Done! Built Heart in Draft Mode ({len(posts)} letters) in {OUTPUT_DIR}")


if __name__ == "__main__":
    main()

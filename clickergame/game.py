import tkinter as tk
from PIL import Image, ImageTk
import os
import random
import json
import time
import threading
import atexit
from datetime import datetime, timedelta

# Game variables
currency = 0
click_power = 1
total_clicks = 0
minigame_unlocked = False
minigame_cooldown_until = 0  # Unix timestamp
minigame2_unlocked = False
minigame2_cooldown_until = 0  # Unix timestamp
minigame3_unlocked = False
minigame3_cooldown_until = 0  # Unix timestamp

# House system variables
houses = {}
house_bonus_power = 0  # Total bonus from all houses
current_interface = "main"  # Track current interface: "main", "house", "minigame"
house_button_widgets = {}  # Store references to house button widgets for individual updates

# Achievement system variables
achievements = {}
house_achievements = {}  # Separate achievements for houses
level_achievements = {}  # Level-based achievements for upgrades
house_level_achievements = {}  # Level-based achievements for houses
achievement_notifications = []  # Queue for achievement notifications
current_achievement_popup = None  # Track current popup to avoid stacking

# Auto clicker system variables
auto_clickers = {}
auto_clicker_thread = None
auto_clicker_running = False

# Multiplier system variables
multiplier_bonuses = {
    'permanent_10': {'name': 'Permanent +10% Power', 'bonus': 0.10, 'purchased': False, 'price': 500000},
    'permanent_25': {'name': 'Permanent +25% Power', 'bonus': 0.25, 'purchased': False, 'price': 1000000},
    'permanent_50': {'name': 'Permanent +50% Power', 'bonus': 0.50, 'purchased': False, 'price': 2500000},
    'permanent_100': {'name': 'Permanent +100% Power', 'bonus': 1.00, 'purchased': False, 'price': 5000000}
}
total_multiplier_bonus = 0.0

# Shop system variables
current_shop_tab = "auto_clickers"
shop_items_frame = None
shop_switch_category_func = None

# Language system - FORCE ENGLISH BY DEFAULT
current_language = "en"
translations = {
    "en": {
        # Main menu (title stays in English for both languages)
        "title": "💰 ULTIMATE\nCLICKER EMPIRE",
        "subtitle": "Build Your Fortune, One Click at a Time",
        "start_button": "🚀 START CLICKING",
        "exit_instruction": "Press ESC to exit fullscreen",

        # Main interface
        "coins": "Coins",
        "power": "Power",
        "total_clicks": "Total Clicks",
        "per_click": "per click",

        # Buttons
        "houses": "Houses",
        "achievements": "Achievements",
        "shop": "Shop",
        "menu": "Menu",

        # Shop
        "auto_clickers": "Auto Clickers",
        "multipliers": "Multipliers",
        "buy": "Buy",
        "owned": "OWNED",
        "purchased": "PURCHASED",

        # Auto clickers
        "turn_on": "Turn ON",
        "turn_off": "Turn OFF",
        "test_auto_clicker": "🧪 Test Auto Clicker System",
        "active": "ACTIVE",
        "inactive": "INACTIVE",
        "clicks_per_sec": "clicks/sec",

        # Multipliers
        "permanent_power": "Permanent +{}% Power",
        "increases_power": "Increases click power by {}%",
        "doubles_power": "Doubles your base click power",

        # Houses
        "level": "Level",
        "upgrade": "Upgrade",
        "max_level": "MAX LEVEL",

        # Achievements
        "achievements": "🏆 ACHIEVEMENTS",
        "achievement_unlocked": "Achievement Unlocked!",
        "close": "Close",
        "total": "Total",
        "upgrades": "Upgrades",
        "houses": "Houses",
        "levels": "Levels",
        "house_levels": "House Levels",
        "filter": "🔍 Filter:",
        "show_only_unlocked": "Show only unlocked",
        "all_achievements": "All Achievements",
        "upgrade_achievements": "Upgrade Achievements",
        "house_achievements": "House Achievements",
        "level_achievements": "Level Achievements",
        "house_level_achievements": "House Level Achievements",
        "page": "Page",
        "of": "of",
        "total_items": "total",
        "return_to_game": "Return to Game",
        "unlocked": "UNLOCKED",
        "locked": "LOCKED",
        "first_purchase": "⚡ First Purchase",
        "first_build": "🏠 First Build",
        "upgrade_levels": "⭐ Upgrade Levels",
        "house_levels_tab": "🏰 House Levels",
        "requirement": "Requirement",
        "purchase": "Purchase",

        # Achievement Names
        "ach_first_steps": "🎯 First Steps",
        "ach_lucky_beginner": "🍀 Lucky Beginner",
        "ach_midas_touch": "✨ Midas Touch",
        "ach_unbreakable": "💎 Unbreakable",
        "ach_cosmic_awakening": "🌌 Cosmic Awakening",
        "ach_infinity_master": "♾️ Infinity Master",
        "ach_speed_demon": "⚡ Speed Demon",
        "ach_lightning_lord": "⚡ Lightning Lord",
        "ach_cyber_enhanced": "🤖 Cyber Enhanced",
        "ach_quantum_master": "🌌 Quantum Master",

        # Achievement Descriptions
        "ach_desc_first_steps": "Purchased your first clicking upgrade",
        "ach_desc_lucky_beginner": "Enhanced your luck with clicking",
        "ach_desc_midas_touch": "Everything you touch turns valuable",
        "ach_desc_unbreakable": "Achieved unbreakable clicking strength",
        "ach_desc_cosmic_awakening": "Harnessed the power of the universe",
        "ach_desc_infinity_master": "Transcended mortal clicking limits",
        "ach_desc_speed_demon": "Supercharged your finger speed",
        "ach_desc_lightning_lord": "React faster than light itself",
        "ach_desc_cyber_enhanced": "Achieved mechanical precision",
        "ach_desc_quantum_master": "Click across multiple realities",

        # More Achievement Names
        "ach_neural_interface": "🧠 Neural Interface",
        "ach_bionic_arms": "🦾 Bionic Arms",
        "ach_time_manipulation": "⏰ Time Manipulation",
        "ach_reality_bender": "🌀 Reality Bender",
        "ach_dimension_walker": "🚪 Dimension Walker",
        "ach_multiverse_tapper": "🌌 Multiverse Tapper",
        "ach_god_mode": "👑 God Mode",
        "ach_universe_creator": "🌟 Universe Creator",

        # More Achievement Descriptions
        "ach_desc_neural_interface": "Direct brain-to-click connection achieved",
        "ach_desc_bionic_arms": "Robotic strength enhancement acquired",
        "ach_desc_time_manipulation": "Bent time to your clicking will",
        "ach_desc_reality_bender": "Warped reality with each click",
        "ach_desc_dimension_walker": "Clicked across dimensions",
        "ach_desc_multiverse_tapper": "Tapped infinite universes",
        "ach_desc_god_mode": "Divine clicking powers unlocked",
        "ach_desc_universe_creator": "Birth new worlds with clicks",

        # House Management Interface
        "house_management": "🏠 HOUSE MANAGEMENT",
        "coins": "Coins",
        "house_bonus": "House Bonus",
        "power": "Power",
        "level": "Level",
        "next": "Next",
        "cost_increases": "Cost increases by",
        "per_level": "per level",
        "upgrade": "Upgrade",
        "buy": "Buy",

        # House Names
        "cottage": "🏠 Cottage",
        "cabin": "🏘️ Cabin",
        "bungalow": "🏡 Bungalow",
        "townhouse": "🏘️ Townhouse",
        "duplex": "🏠 Duplex",
        "villa": "🏛️ Villa",
        "mansion": "🏰 Mansion",
        "estate": "🏞️ Estate",
        "castle": "🏰 Castle",
        "palace": "🏰 Palace",

        # House Descriptions
        "desc_cabin": "Rustic wooden retreat",
        "desc_bungalow": "Single-story comfort",
        "desc_townhouse": "Urban living space",
        "desc_duplex": "Two-family dwelling",
        "desc_estate": "Sprawling luxury property",

        # More House Descriptions - Tier 1
        "desc_ranch": "Sprawling single level",
        "desc_colonial": "Classic American style",
        "desc_victorian": "Ornate period home",
        "desc_farmhouse": "Rural family home",
        "desc_craftsman": "Handcrafted beauty",
        "desc_tudor": "Medieval-inspired design",
        "desc_mediterranean": "Coastal elegance",
        "desc_modern": "Contemporary design",
        "desc_split_level": "Multi-tier living",
        "desc_cape_cod": "New England charm",
        "desc_log_home": "Natural wood living",
        "desc_a_frame": "Triangular architecture",
        "desc_geodesic": "Futuristic sphere",
        "desc_earthship": "Eco-friendly dwelling",
        "desc_tiny_house": "Minimalist living",

        # Tier 2: Luxury House Descriptions
        "desc_chateau": "French castle home",
        "desc_penthouse": "Sky-high luxury",
        "desc_beach_house": "Oceanfront retreat",
        "desc_mountain_lodge": "Alpine getaway",
        "desc_lake_house": "Waterfront serenity",
        "desc_ski_chalet": "Winter wonderland",
        "desc_wine_estate": "Vineyard mansion",
        "desc_horse_ranch": "Equestrian paradise",
        "desc_golf_mansion": "Course-side luxury",
        "desc_yacht_club": "Nautical elegance",
        "desc_country_club": "Elite social hub",
        "desc_resort_villa": "Tropical paradise",
        "desc_fortress": "Impregnable stronghold",
        "desc_citadel": "Ancient stronghold",
        "desc_keep": "Tower of power",

        # Tier 3: Magical House Descriptions
        "desc_wizard_tower": "Mystical spire",
        "desc_enchanted_cottage": "Fairy tale home",
        "desc_crystal_palace": "Gemstone mansion",
        "desc_floating_castle": "Sky-bound fortress",
        "desc_underwater_dome": "Aquatic sanctuary",
        "desc_tree_mansion": "Living wood palace",
        "desc_ice_palace": "Frozen wonderland",
        "desc_fire_temple": "Blazing sanctuary",
        "desc_wind_spire": "Aerial tower",
        "desc_earth_dome": "Geological marvel",
        "desc_shadow_keep": "Dark fortress",
        "desc_light_cathedral": "Radiant temple",
        "desc_time_tower": "Temporal spire",
        "desc_space_station": "Orbital habitat",
        "desc_dimension_gate": "Portal nexus",
        "desc_void_citadel": "Emptiness fortress",
        "desc_dream_palace": "Subconscious realm",
        "desc_nightmare_tower": "Fear incarnate",
        "desc_soul_sanctuary": "Spirit dwelling",
        "desc_mind_maze": "Psychic labyrinth",

        # Tier 4: Cosmic House Descriptions
        "desc_star_forge": "Stellar workshop",
        "desc_galaxy_hub": "Cosmic center",
        "desc_nebula_nest": "Stardust home",
        "desc_black_hole_base": "Gravity well",
        "desc_quasar_quarters": "Energy beacon",
        "desc_pulsar_palace": "Spinning star home",
        "desc_supernova_suite": "Explosive dwelling",
        "desc_wormhole_way": "Space-time tunnel",
        "desc_multiverse_manor": "Reality nexus",
        "desc_infinity_isle": "Endless expanse",
        "desc_eternity_estate": "Timeless realm",
        "desc_omnipotent_oasis": "All-powerful refuge",
        "desc_transcendent_tower": "Beyond reality",
        "desc_absolute_abode": "Perfect dwelling",
        "desc_divine_domain": "Godly residence",
        "desc_celestial_citadel": "Heavenly fortress",
        "desc_seraphim_sanctuary": "Angelic haven",
        "desc_archangel_arcade": "Divine entertainment",
        "desc_cherub_chamber": "Innocent dwelling",
        "desc_throne_room": "Seat of power",

        # Tier 5: Ultimate House Descriptions
        "desc_creation_core": "Genesis center",
        "desc_destruction_dome": "Apocalypse hub",
        "desc_balance_bastion": "Equilibrium fortress",
        "desc_chaos_castle": "Disorder palace",
        "desc_order_observatory": "Structure spire",
        "desc_fate_fortress": "Destiny dwelling",
        "desc_luck_lodge": "Fortune home",
        "desc_karma_keep": "Cosmic justice",
        "desc_dharma_dome": "Righteous refuge",
        "desc_nirvana_nest": "Enlightened abode",
        "desc_samsara_suite": "Cycle sanctuary",
        "desc_moksha_manor": "Liberation lodge",
        "desc_brahman_base": "Universal unity",
        "desc_atman_abode": "Soul essence",
        "desc_consciousness_core": "Awareness center",
        "desc_existence_estate": "Being itself",
        "desc_reality_realm": "Truth domain",
        "desc_truth_tower": "Absolute knowledge",
        "desc_wisdom_way": "Sage sanctuary",
        "desc_omniscience_oasis": "All-knowing abode",

        # More House Names
        "ranch": "🏡 Ranch House",
        "colonial": "🏛️ Colonial",
        "victorian": "🏰 Victorian",
        "farmhouse": "🚜 Farmhouse",
        "craftsman": "🔨 Craftsman",
        "tudor": "🏰 Tudor",
        "mediterranean": "🌴 Mediterranean",
        "modern": "🏢 Modern House",
        "split_level": "📐 Split Level",
        "cape_cod": "⛵ Cape Cod",
        "log_home": "🪵 Log Home",
        "a_frame": "📐 A-Frame",
        "geodesic": "🔮 Geodesic Dome",
        "earthship": "🌍 Earthship",
        "tiny_house": "🏠 Tiny House",

        # Tier 2: Luxury Houses
        "chateau": "🏰 Chateau",
        "penthouse": "🏙️ Penthouse",
        "beach_house": "🏖️ Beach House",
        "mountain_lodge": "🏔️ Mountain Lodge",
        "lake_house": "🏞️ Lake House",
        "ski_chalet": "⛷️ Ski Chalet",
        "wine_estate": "🍷 Wine Estate",
        "horse_ranch": "🐎 Horse Ranch",
        "golf_mansion": "⛳ Golf Mansion",
        "yacht_club": "⛵ Yacht Club",
        "country_club": "🏌️ Country Club",
        "resort_villa": "🏝️ Resort Villa",
        "fortress": "🛡️ Fortress",
        "citadel": "🏛️ Citadel",
        "keep": "🗼 Keep",

        # Tier 3: Magical Houses
        "wizard_tower": "🧙 Wizard Tower",
        "enchanted_cottage": "✨ Enchanted Cottage",
        "crystal_palace": "💎 Crystal Palace",
        "floating_castle": "☁️ Floating Castle",
        "underwater_dome": "🌊 Underwater Dome",
        "tree_mansion": "🌳 Tree Mansion",
        "ice_palace": "❄️ Ice Palace",
        "fire_temple": "🔥 Fire Temple",
        "wind_spire": "💨 Wind Spire",
        "earth_dome": "🌍 Earth Dome",
        "shadow_keep": "🌑 Shadow Keep",
        "light_cathedral": "☀️ Light Cathedral",
        "time_tower": "⏰ Time Tower",
        "space_station": "🚀 Space Station",
        "dimension_gate": "🌀 Dimension Gate",
        "void_citadel": "🕳️ Void Citadel",
        "dream_palace": "💭 Dream Palace",
        "nightmare_tower": "👹 Nightmare Tower",
        "soul_sanctuary": "👻 Soul Sanctuary",
        "mind_maze": "🧠 Mind Maze",

        # Tier 4: Cosmic Houses
        "star_forge": "⭐ Star Forge",
        "galaxy_hub": "🌌 Galaxy Hub",
        "nebula_nest": "🌠 Nebula Nest",
        "black_hole_base": "⚫ Black Hole Base",
        "quasar_quarters": "💫 Quasar Quarters",
        "pulsar_palace": "🌟 Pulsar Palace",
        "supernova_suite": "💥 Supernova Suite",
        "wormhole_way": "🕳️ Wormhole Way",
        "multiverse_manor": "🌐 Multiverse Manor",
        "infinity_isle": "♾️ Infinity Isle",
        "eternity_estate": "⏳ Eternity Estate",
        "omnipotent_oasis": "🔮 Omnipotent Oasis",
        "transcendent_tower": "✨ Transcendent Tower",
        "absolute_abode": "⚡ Absolute Abode",
        "divine_domain": "👑 Divine Domain",
        "celestial_citadel": "☁️ Celestial Citadel",
        "seraphim_sanctuary": "👼 Seraphim Sanctuary",
        "archangel_arcade": "😇 Archangel Arcade",
        "cherub_chamber": "👶 Cherub Chamber",
        "throne_room": "👑 Throne Room",

        # Tier 5: Ultimate Houses
        "creation_core": "🌟 Creation Core",
        "destruction_dome": "💥 Destruction Dome",
        "balance_bastion": "⚖️ Balance Bastion",
        "chaos_castle": "🌪️ Chaos Castle",
        "order_observatory": "📐 Order Observatory",
        "fate_fortress": "🎭 Fate Fortress",
        "luck_lodge": "🍀 Luck Lodge",
        "karma_keep": "☯️ Karma Keep",
        "dharma_dome": "🕉️ Dharma Dome",
        "nirvana_nest": "🧘 Nirvana Nest",
        "samsara_suite": "🔄 Samsara Suite",
        "moksha_manor": "🕊️ Moksha Manor",
        "brahman_base": "🕉️ Brahman Base",
        "atman_abode": "👁️ Atman Abode",
        "consciousness_core": "🧠 Consciousness Core",
        "existence_estate": "🌌 Existence Estate",
        "reality_realm": "🌍 Reality Realm",
        "truth_tower": "💡 Truth Tower",
        "wisdom_way": "📚 Wisdom Way",
        "omniscience_oasis": "🔮 Omniscience Oasis",

        # Minigames
        "minigame": "Minigame",
        "speed_clicking": "Speed Clicking",
        "memory_game": "Memory Game",
        "reaction_time": "Reaction Time",

        # Notifications
        "language_selected": "Language: English",
        "not_enough_coins": "Not enough coins!",
        "purchased_item": "Purchased {} for {:,} coins!",
        "status_purchased": "✅ PURCHASED",

        # Menu options
        "emergency_exit": "Emergency Exit",
        "save_game": "Save Game",
        "load_game": "Load Game",

        # Upgrades
        "more_clicks": "⚡ More Clicks",
        "lucky_fingers": "🍀 Lucky Fingers",
        "golden_touch": "✨ Golden Touch",
        "diamond_hands": "💎 Diamond Hands",
        "cosmic_power": "🌌 Cosmic Power",
        "infinity_clicker": "♾️ Infinity Clicker",
        "turbo_fingers": "⚡ Turbo Fingers",
        "lightning_reflexes": "⚡ Lightning Reflexes",
        "cyber_enhancement": "🤖 Cyber Enhancement",
        "quantum_clicking": "⚛️ Quantum Clicking",
        "neural_interface": "🧠 Neural Interface",
        "bionic_arms": "🦾 Bionic Arms",
        "time_manipulation": "⏰ Time Manipulation",
        "reality_bender": "🌀 Reality Bender",
        "dimension_walker": "🚪 Dimension Walker",
        "multiverse_tapper": "🌌 Multiverse Tapper",
        "god_mode": "👑 God Mode",
        "universe_creator": "🌟 Universe Creator",
        "omnipotent_clicker": "🔮 Omnipotent Clicker",
        "transcendent_being": "✨ Transcendent Being",
        "abstract_entity": "👻 Abstract Entity",
        "concept_manipulator": "💭 Concept Manipulator",
        "logic_defier": "🚫 Logic Defier",
        "mathematics_breaker": "🔢 Mathematics Breaker",
        "infinity_surpasser": "♾️ Infinity Surpasser",
        "beyond_comprehension": "🌫️ Beyond Comprehension",
        "absolute_clicking": "⭐ Absolute Clicking",
        "paradox_wielder": "🔄 Paradox Wielder",
        "singularity_master": "⚫ Singularity Master",
        "existence_controller": "🎭 Existence Controller",
        "final_evolution": "🏆 Final Evolution",

        # Houses
        "small_house": "Small House",
        "cottage": "Cottage",
        "villa": "Villa",
        "mansion": "Mansion",
        "castle": "Castle",
        "palace": "Palace",
        "skyscraper": "Skyscraper",
        "space_station": "Space Station",
        "moon_base": "Moon Base",
        "mars_colony": "Mars Colony",

        # Auto Clickers
        "basic_clicker": "Basic Auto Clicker",
        "fast_clicker": "Fast Auto Clicker",
        "turbo_clicker": "Turbo Auto Clicker",
        "mega_clicker": "Mega Auto Clicker",
        "ultra_clicker": "Ultra Auto Clicker",
        "quantum_clicker": "Quantum Auto Clicker",
        "cosmic_clicker": "Cosmic Auto Clicker",
        "divine_clicker": "Divine Auto Clicker",
        "infinity_auto_clicker": "Infinity Auto Clicker",
        "omnipotent_auto_clicker": "Omnipotent Auto Clicker",

        # Upgrade Descriptions
        "desc_more_clicks": "Basic clicking power boost",
        "desc_lucky_fingers": "Double your luck with each click",
        "desc_golden_touch": "Everything you touch turns valuable",
        "desc_diamond_hands": "Unbreakable clicking strength",
        "desc_cosmic_power": "Harness the power of the universe",
        "desc_infinity_clicker": "Transcend mortal clicking limits",
        "desc_turbo_fingers": "Supercharged finger speed",
        "desc_lightning_reflexes": "React faster than light",
        "desc_cyber_enhancement": "Mechanical precision clicking",
        "desc_quantum_clicking": "Click multiple realities at once",
        "desc_neural_interface": "Direct brain-to-click connection",
        "desc_bionic_arms": "Robotic strength enhancement",
        "desc_time_manipulation": "Bend time to your clicking will",
        "desc_reality_bender": "Warp reality with each click",
        "desc_dimension_walker": "Click across dimensions",
        "desc_multiverse_tapper": "Tap infinite universes",
        "desc_god_mode": "Divine clicking powers",
        "desc_universe_creator": "Birth new worlds with clicks",
        "desc_omnipotent_clicker": "All-powerful clicking force",
        "desc_transcendent_being": "Beyond mortal comprehension",
        "desc_abstract_entity": "Exist as pure clicking concept",
        "desc_concept_manipulator": "Control the idea of clicking",
        "desc_logic_defier": "Break the rules of reality",
        "desc_mathematics_breaker": "Shatter mathematical limits",
        "desc_infinity_surpasser": "Go beyond infinite power",
        "desc_beyond_comprehension": "Incomprehensible clicking force",
        "desc_absolute_clicking": "Perfect clicking mastery",
        "desc_paradox_wielder": "Embrace impossible contradictions",
        "desc_singularity_master": "Control the ultimate point",
        "desc_existence_controller": "Master of all that is",
        "desc_final_evolution": "The ultimate clicking form",

        # House Descriptions
        "desc_small_house": "A modest beginning to your property empire",
        "desc_cottage": "Cozy countryside dwelling with charm",
        "desc_villa": "Elegant residence with luxury amenities",
        "desc_mansion": "Grand estate showcasing your wealth",
        "desc_castle": "Medieval fortress of power and prestige",
        "desc_palace": "Royal residence fit for clicking royalty",
        "desc_skyscraper": "Towering monument to your success",
        "desc_space_station": "Orbital outpost among the stars",
        "desc_moon_base": "Lunar facility for cosmic expansion",
        "desc_mars_colony": "Red planet settlement for the ultimate clicker",

        # Auto Clicker Descriptions
        "desc_basic_clicker": "Clicks 1 time per second",
        "desc_fast_clicker": "Clicks 2 times per second",
        "desc_turbo_clicker": "Clicks 5 times per second",
        "desc_mega_clicker": "Clicks 10 times per second",
        "desc_ultra_clicker": "Clicks 20 times per second",
        "desc_quantum_clicker": "Clicks 50 times per second",
        "desc_cosmic_clicker": "Clicks 100 times per second",
        "desc_divine_clicker": "Clicks 200 times per second",
        "desc_infinite_clicker": "Clicks 500 times per second",
        "desc_omnipotent_clicker": "Clicks 1000 times per second",

        # Auto Clicker Interface
        "auto_clicker_status": "🔧 Auto Clicker System Status",
        "status": "Status",
        "active_clickers": "Active Clickers",
        "running": "Running",
        "stopped": "Stopped",
        "test_auto_clicker": "🧪 Test Auto Clicker System",

        # ALL House Names - English (Explicit)
        "ranch": "🏡 Ranch House",
        "colonial": "🏛️ Colonial",
        "victorian": "🏰 Victorian",
        "farmhouse": "🚜 Farmhouse",
        "craftsman": "🔨 Craftsman",
        "tudor": "🏰 Tudor",
        "mediterranean": "🌴 Mediterranean",
        "modern": "🏢 Modern House",
        "split_level": "📐 Split Level",
        "cape_cod": "⛵ Cape Cod",
        "log_home": "🪵 Log Home",
        "a_frame": "📐 A-Frame",
        "geodesic": "🔮 Geodesic Dome",
        "earthship": "🌍 Earthship",
        "tiny_house": "🏠 Tiny House",

        # Tier 2: Luxury Houses - English
        "chateau": "🏰 Chateau",
        "penthouse": "🏙️ Penthouse",
        "beach_house": "🏖️ Beach House",
        "mountain_lodge": "🏔️ Mountain Lodge",
        "lake_house": "🏞️ Lake House",
        "ski_chalet": "⛷️ Ski Chalet",
        "wine_estate": "🍷 Wine Estate",
        "horse_ranch": "🐎 Horse Ranch",
        "golf_mansion": "⛳ Golf Mansion",
        "yacht_club": "⛵ Yacht Club",
        "country_club": "🏌️ Country Club",
        "resort_villa": "🏝️ Resort Villa",
        "fortress": "🛡️ Fortress",
        "citadel": "🏛️ Citadel",
        "keep": "🗼 Keep",

        # Tier 3: Magical Houses - English
        "wizard_tower": "🧙 Wizard Tower",
        "enchanted_cottage": "✨ Enchanted Cottage",
        "crystal_palace": "💎 Crystal Palace",
        "floating_castle": "☁️ Floating Castle",
        "underwater_dome": "🌊 Underwater Dome",
        "tree_mansion": "🌳 Tree Mansion",
        "ice_palace": "❄️ Ice Palace",
        "fire_temple": "🔥 Fire Temple",
        "wind_spire": "💨 Wind Spire",
        "earth_dome": "🌍 Earth Dome",
        "shadow_keep": "🌑 Shadow Keep",
        "light_cathedral": "☀️ Light Cathedral",
        "time_tower": "⏰ Time Tower",
        "space_station": "🚀 Space Station",
        "dimension_gate": "🌀 Dimension Gate",
        "void_citadel": "🕳️ Void Citadel",
        "dream_palace": "💭 Dream Palace",
        "nightmare_tower": "👹 Nightmare Tower",
        "soul_sanctuary": "👻 Soul Sanctuary",
        "mind_maze": "🧠 Mind Maze",

        # Tier 4: Cosmic Houses - English
        "star_forge": "⭐ Star Forge",
        "galaxy_hub": "🌌 Galaxy Hub",
        "nebula_nest": "🌠 Nebula Nest",
        "black_hole_base": "⚫ Black Hole Base",
        "quasar_quarters": "💫 Quasar Quarters",
        "pulsar_palace": "🌟 Pulsar Palace",
        "supernova_suite": "💥 Supernova Suite",
        "wormhole_way": "🕳️ Wormhole Way",
        "multiverse_manor": "🌐 Multiverse Manor",
        "infinity_isle": "♾️ Infinity Isle",
        "eternity_estate": "⏳ Eternity Estate",
        "omnipotent_oasis": "🔮 Omnipotent Oasis",
        "transcendent_tower": "✨ Transcendent Tower",
        "absolute_abode": "⚡ Absolute Abode",
        "divine_domain": "👑 Divine Domain",
        "celestial_citadel": "☁️ Celestial Citadel",
        "seraphim_sanctuary": "👼 Seraphim Sanctuary",
        "archangel_arcade": "😇 Archangel Arcade",
        "cherub_chamber": "👶 Cherub Chamber",
        "throne_room": "👑 Throne Room",

        # Tier 5: Ultimate Houses - English
        "creation_core": "🌟 Creation Core",
        "destruction_dome": "💥 Destruction Dome",
        "balance_bastion": "⚖️ Balance Bastion",
        "chaos_castle": "🌪️ Chaos Castle",
        "order_observatory": "📐 Order Observatory",
        "fate_fortress": "🎭 Fate Fortress",
        "luck_lodge": "🍀 Luck Lodge",
        "karma_keep": "☯️ Karma Keep",
        "dharma_dome": "🕉️ Dharma Dome",
        "nirvana_nest": "🧘 Nirvana Nest",
        "samsara_suite": "🔄 Samsara Suite",
        "moksha_manor": "🕊️ Moksha Manor",
        "brahman_base": "🕉️ Brahman Base",
        "atman_abode": "👁️ Atman Abode",
        "consciousness_core": "🧠 Consciousness Core",
        "existence_estate": "🌌 Existence Estate",
        "reality_realm": "🌍 Reality Realm",
        "truth_tower": "💡 Truth Tower",
        "wisdom_way": "📚 Wisdom Way",
        "omniscience_oasis": "🔮 Omniscience Oasis",

        # ALL House Descriptions - English (Explicit)
        "desc_ranch": "Sprawling single level",
        "desc_colonial": "Classic American style",
        "desc_victorian": "Ornate period home",
        "desc_farmhouse": "Rural family home",
        "desc_craftsman": "Handcrafted beauty",
        "desc_tudor": "Medieval-inspired design",
        "desc_mediterranean": "Coastal elegance",
        "desc_modern": "Contemporary design",
        "desc_split_level": "Multi-tier living",
        "desc_cape_cod": "New England charm",
        "desc_log_home": "Natural wood living",
        "desc_a_frame": "Triangular architecture",
        "desc_geodesic": "Futuristic sphere",
        "desc_earthship": "Eco-friendly dwelling",
        "desc_tiny_house": "Minimalist living",

        # Tier 2: Luxury House Descriptions - English
        "desc_chateau": "French castle home",
        "desc_penthouse": "Sky-high luxury",
        "desc_beach_house": "Oceanfront retreat",
        "desc_mountain_lodge": "Alpine getaway",
        "desc_lake_house": "Waterfront serenity",
        "desc_ski_chalet": "Winter wonderland",
        "desc_wine_estate": "Vineyard mansion",
        "desc_horse_ranch": "Equestrian paradise",
        "desc_golf_mansion": "Course-side luxury",
        "desc_yacht_club": "Nautical elegance",
        "desc_country_club": "Elite social hub",
        "desc_resort_villa": "Tropical paradise",
        "desc_fortress": "Impregnable stronghold",
        "desc_citadel": "Ancient stronghold",
        "desc_keep": "Tower of power",

        # Tier 3: Magical House Descriptions - English
        "desc_wizard_tower": "Mystical spire",
        "desc_enchanted_cottage": "Fairy tale home",
        "desc_crystal_palace": "Gemstone mansion",
        "desc_floating_castle": "Sky-bound fortress",
        "desc_underwater_dome": "Aquatic sanctuary",
        "desc_tree_mansion": "Living wood palace",
        "desc_ice_palace": "Frozen wonderland",
        "desc_fire_temple": "Blazing sanctuary",
        "desc_wind_spire": "Aerial tower",
        "desc_earth_dome": "Geological marvel",
        "desc_shadow_keep": "Dark fortress",
        "desc_light_cathedral": "Radiant temple",
        "desc_time_tower": "Temporal spire",
        "desc_space_station": "Orbital habitat",
        "desc_dimension_gate": "Portal nexus",
        "desc_void_citadel": "Emptiness fortress",
        "desc_dream_palace": "Subconscious realm",
        "desc_nightmare_tower": "Fear incarnate",
        "desc_soul_sanctuary": "Spirit dwelling",
        "desc_mind_maze": "Psychic labyrinth",

        # Tier 4: Cosmic House Descriptions - English
        "desc_star_forge": "Stellar workshop",
        "desc_galaxy_hub": "Cosmic center",
        "desc_nebula_nest": "Stardust home",
        "desc_black_hole_base": "Gravity well",
        "desc_quasar_quarters": "Energy beacon",
        "desc_pulsar_palace": "Spinning star home",
        "desc_supernova_suite": "Explosive dwelling",
        "desc_wormhole_way": "Space-time tunnel",
        "desc_multiverse_manor": "Reality nexus",
        "desc_infinity_isle": "Endless expanse",
        "desc_eternity_estate": "Timeless realm",
        "desc_omnipotent_oasis": "All-powerful refuge",
        "desc_transcendent_tower": "Beyond reality",
        "desc_absolute_abode": "Perfect dwelling",
        "desc_divine_domain": "Godly residence",
        "desc_celestial_citadel": "Heavenly fortress",
        "desc_seraphim_sanctuary": "Angelic haven",
        "desc_archangel_arcade": "Divine entertainment",
        "desc_cherub_chamber": "Innocent dwelling",
        "desc_throne_room": "Seat of power",

        # Tier 5: Ultimate House Descriptions - English
        "desc_creation_core": "Genesis center",
        "desc_destruction_dome": "Apocalypse hub",
        "desc_balance_bastion": "Equilibrium fortress",
        "desc_chaos_castle": "Disorder palace",
        "desc_order_observatory": "Structure spire",
        "desc_fate_fortress": "Destiny dwelling",
        "desc_luck_lodge": "Fortune home",
        "desc_karma_keep": "Cosmic justice",
        "desc_dharma_dome": "Righteous refuge",
        "desc_nirvana_nest": "Enlightened abode",
        "desc_samsara_suite": "Cycle sanctuary",
        "desc_moksha_manor": "Liberation lodge",
        "desc_brahman_base": "Universal unity",
        "desc_atman_abode": "Soul essence",
        "desc_consciousness_core": "Awareness center",
        "desc_existence_estate": "Being itself",
        "desc_reality_realm": "Truth domain",
        "desc_truth_tower": "Absolute knowledge",
        "desc_wisdom_way": "Sage sanctuary",
        "desc_omniscience_oasis": "All-knowing abode",

        # Interface Elements - English (Explicit)
        "level": "Level",
        "power": "Power",
        "next": "Next",
        "buy": "Buy",
        "upgrade": "Upgrade",
        "owned": "OWNED",
        "purchased": "PURCHASED",
        "cost_increases": "Cost increases by",
        "per_level": "per level",
        "houses": "Houses",
        "achievements": "Achievements",
        "shop": "Shop",
        "menu": "Menu",
        "coins": "Coins",
        "total_clicks": "Total Clicks",
        "per_click": "per click",
        "language_selected": "Language: English",
        "not_enough_coins": "Not enough coins!",
        "purchased_item": "Purchased {} for {:,} coins!",
        "status_purchased": "✅ PURCHASED",

        # Minigame Translations - English
        "minigame1_title": "🎮 CLICK CHALLENGE",
        "minigame1_button": "🎮 Click Challenge",
        "minigame1_instructions": "Click the button as many times as you can in 10 seconds!\nEarn MASSIVE bonus coins for your score.",
        "minigame1_click_button": "CLICK ME!",
        "minigame1_score": "Score: {}",
        "minigame1_time": "Time: {}s",
        "minigame1_result": "Time's up!\nYou scored {}!\nYou earned {:,} coins!\nMinigame will be available again in 10 minutes.",

        "minigame2_title": "🎯 SPEED CHALLENGE",
        "minigame2_button": "🎯 Speed Challenge",
        "minigame2_instructions": "Click as fast as you can in 5 seconds!\nSpeed is everything in this challenge.",
        "minigame2_click_button": "SPEED CLICK!",
        "minigame2_score": "Speed Score: {}",
        "minigame2_time": "Time: {}s",
        "minigame2_result": "Time's up!\nSpeed Score: {}!\nYou earned {:,} coins!\nSpeed Challenge available again in 10 minutes.",

        "minigame3_title": "⚡ GODLY CLICKER",
        "minigame3_button": "⚡ Godly Clicker",
        "minigame3_instructions": "Click the button as many times as you can in 10 seconds!\nEarn MASSIVE bonus coins for your score.",
        "minigame3_click_button": "CLICK ME!",
        "minigame3_score": "Score: {}",
        "minigame3_time": "Time: {}s",
        "minigame3_result": "Time's up!\nYou scored {}!\nYou earned {:,} coins!\nGodly Clicker available again in 10 minutes.",

        "cooldown": "Cooldown",
        "return_to_game": "← Return to Game",

        # Achievement Interface - English
        "achievements": "🏆 Achievements",
        "achievements_title": "🏆 ACHIEVEMENTS",
        "total_progress": "Total Progress",
        "upgrade_achievements": "Upgrade Achievements",
        "house_achievements": "House Achievements",
        "level_achievements": "Level Achievements",
        "house_level_achievements": "House Level Achievements",
        "search_achievements": "Search achievements...",
        "show_unlocked_only": "Show unlocked only",
        "upgrades_tab": "🎯 Upgrades",
        "houses_tab": "🏠 Houses",
        "upgrade_levels": "⭐ Upgrade Levels",
        "house_levels_tab": "🏰 House Levels",
        "requirement": "Requirement",
        "unlocked_on": "Unlocked on",
        "not_unlocked": "Not unlocked",
        "page": "Page",
        "of": "of",
        "previous": "Previous",
        "next": "Next",
        "no_achievements_found": "No achievements found",
        "build_requirement": "Requirement: Build {}",
        "level_requirement": "Requirement: Reach level {} with {}",
        "house_level_requirement": "Requirement: Upgrade {} to level {}",
        "levels": "Levels",
        "house_levels": "House Levels",
        "total": "Total",
        "filter": "Filter:",
        "total_items": "items",

        # Complete Achievement Names - English
        "ach_omnipotent_clicker": "🔮 Omnipotent",
        "ach_transcendent_being": "✨ Transcendent",
        "ach_abstract_entity": "👻 Abstract Form",
        "ach_concept_manipulator": "💭 Concept Master",
        "ach_logic_defier": "🚫 Logic Breaker",
        "ach_mathematics_breaker": "🔢 Math Destroyer",
        "ach_infinity_surpasser": "♾️ Beyond Infinite",
        "ach_beyond_comprehension": "🌫️ Incomprehensible",
        "ach_absolute_clicking": "⭐ Perfect Mastery",
        "ach_paradox_wielder": "🔄 Paradox Master",
        "ach_singularity_master": "⚫ Singularity Lord",
        "ach_existence_controller": "🎭 Existence Master",
        "ach_final_evolution": "🏆 Ultimate Form",

        # Complete Achievement Descriptions - English
        "ach_desc_omnipotent_clicker": "All-powerful clicking force unleashed",
        "ach_desc_transcendent_being": "Beyond mortal comprehension",
        "ach_desc_abstract_entity": "Exist as pure clicking concept",
        "ach_desc_concept_manipulator": "Control the idea of clicking",
        "ach_desc_logic_defier": "Broke the rules of reality",
        "ach_desc_mathematics_breaker": "Shattered mathematical limits",
        "ach_desc_infinity_surpasser": "Went beyond infinite power",
        "ach_desc_beyond_comprehension": "Incomprehensible clicking force",
        "ach_desc_absolute_clicking": "Perfect clicking mastery achieved",
        "ach_desc_paradox_wielder": "Embraced impossible contradictions",
        "ach_desc_singularity_master": "Controlled the ultimate point",
        "ach_desc_existence_controller": "Master of all that is",
        "ach_desc_final_evolution": "The ultimate clicking evolution",
    },
    "fr": {
        # Main menu (title stays in English for both languages)
        "title": "💰 ULTIMATE\nCLICKER EMPIRE",
        "subtitle": "Construisez Votre Fortune, Un Clic à la Fois",
        "start_button": "🚀 COMMENCER À CLIQUER",
        "exit_instruction": "Appuyez sur ESC pour quitter le plein écran",

        # Main interface
        "coins": "Pièces",
        "power": "Puissance",
        "total_clicks": "Clics Totaux",
        "per_click": "par clic",

        # Buttons
        "houses": "Maisons",
        "achievements": "Succès",
        "shop": "Boutique",
        "menu": "Menu",

        # Shop
        "auto_clickers": "Cliqueurs Auto",
        "multipliers": "Multiplicateurs",
        "buy": "Acheter",
        "owned": "POSSÉDÉ",
        "purchased": "ACHETÉ",

        # Auto clickers
        "turn_on": "Activer",
        "turn_off": "Désactiver",
        "test_auto_clicker": "🧪 Tester le Système de Cliqueur Auto",
        "active": "ACTIF",
        "inactive": "INACTIF",
        "clicks_per_sec": "clics/sec",

        # House Names - French
        "ranch": "🏡 Maison Ranch",
        "colonial": "🏛️ Colonial",
        "victorian": "🏰 Victorien",
        "farmhouse": "🚜 Ferme",
        "craftsman": "🔨 Artisan",
        "tudor": "🏰 Tudor",
        "mediterranean": "🌴 Méditerranéen",
        "modern": "🏢 Maison Moderne",
        "split_level": "📐 Niveau Divisé",
        "cape_cod": "⛵ Cape Cod",
        "log_home": "🪵 Maison en Rondins",
        "a_frame": "📐 Charpente en A",
        "geodesic": "🔮 Dôme Géodésique",
        "earthship": "🌍 Vaisseau Terrestre",
        "tiny_house": "🏠 Petite Maison",

        # Tier 2: Luxury Houses - French
        "chateau": "🏰 Château",
        "penthouse": "🏙️ Penthouse",
        "beach_house": "🏖️ Maison de Plage",
        "mountain_lodge": "🏔️ Chalet de Montagne",
        "lake_house": "🏞️ Maison du Lac",
        "ski_chalet": "⛷️ Chalet de Ski",
        "wine_estate": "🍷 Domaine Viticole",
        "horse_ranch": "🐎 Ranch de Chevaux",
        "golf_mansion": "⛳ Manoir de Golf",
        "yacht_club": "⛵ Club de Yacht",
        "country_club": "🏌️ Club de Campagne",
        "resort_villa": "🏝️ Villa de Complexe",
        "fortress": "🛡️ Forteresse",
        "citadel": "🏛️ Citadelle",
        "keep": "🗼 Donjon",

        # Tier 3: Magical Houses - French
        "wizard_tower": "🧙 Tour de Sorcier",
        "enchanted_cottage": "✨ Chaumière Enchantée",
        "crystal_palace": "💎 Palais de Cristal",
        "floating_castle": "☁️ Château Flottant",
        "underwater_dome": "🌊 Dôme Sous-Marin",
        "tree_mansion": "🌳 Manoir Arbre",
        "ice_palace": "❄️ Palais de Glace",
        "fire_temple": "🔥 Temple de Feu",
        "wind_spire": "💨 Flèche du Vent",
        "earth_dome": "🌍 Dôme de Terre",
        "shadow_keep": "🌑 Donjon d'Ombre",
        "light_cathedral": "☀️ Cathédrale de Lumière",
        "time_tower": "⏰ Tour du Temps",
        "space_station": "🚀 Station Spatiale",
        "dimension_gate": "🌀 Porte Dimensionnelle",
        "void_citadel": "🕳️ Citadelle du Vide",
        "dream_palace": "💭 Palais des Rêves",
        "nightmare_tower": "👹 Tour des Cauchemars",
        "soul_sanctuary": "👻 Sanctuaire de l'Âme",
        "mind_maze": "🧠 Labyrinthe Mental",

        # Tier 4: Cosmic Houses - French
        "star_forge": "⭐ Forge Stellaire",
        "galaxy_hub": "🌌 Centre Galactique",
        "nebula_nest": "🌠 Nid de Nébuleuse",
        "black_hole_base": "⚫ Base de Trou Noir",
        "quasar_quarters": "💫 Quartiers de Quasar",
        "pulsar_palace": "🌟 Palais de Pulsar",
        "supernova_suite": "💥 Suite de Supernova",
        "wormhole_way": "🕳️ Voie de Trou de Ver",
        "multiverse_manor": "🌐 Manoir du Multivers",
        "infinity_isle": "♾️ Île de l'Infini",
        "eternity_estate": "⏳ Domaine de l'Éternité",
        "omnipotent_oasis": "🔮 Oasis Omnipotente",
        "transcendent_tower": "✨ Tour Transcendante",
        "absolute_abode": "⚡ Demeure Absolue",
        "divine_domain": "👑 Domaine Divin",
        "celestial_citadel": "☁️ Citadelle Céleste",
        "seraphim_sanctuary": "👼 Sanctuaire des Séraphins",
        "archangel_arcade": "😇 Arcade des Archanges",
        "cherub_chamber": "👶 Chambre des Chérubins",
        "throne_room": "👑 Salle du Trône",

        # Tier 5: Ultimate Houses - French
        "creation_core": "🌟 Noyau de Création",
        "destruction_dome": "💥 Dôme de Destruction",
        "balance_bastion": "⚖️ Bastion d'Équilibre",
        "chaos_castle": "🌪️ Château du Chaos",
        "order_observatory": "📐 Observatoire de l'Ordre",
        "fate_fortress": "🎭 Forteresse du Destin",
        "luck_lodge": "🍀 Pavillon de la Chance",
        "karma_keep": "☯️ Donjon du Karma",
        "dharma_dome": "🕉️ Dôme du Dharma",
        "nirvana_nest": "🧘 Nid du Nirvana",
        "samsara_suite": "🔄 Suite du Samsara",
        "moksha_manor": "🕊️ Manoir du Moksha",
        "brahman_base": "🕉️ Base du Brahman",
        "atman_abode": "👁️ Demeure de l'Atman",
        "consciousness_core": "🧠 Noyau de Conscience",
        "existence_estate": "🌌 Domaine de l'Existence",
        "reality_realm": "🌍 Royaume de la Réalité",
        "truth_tower": "💡 Tour de la Vérité",
        "wisdom_way": "📚 Voie de la Sagesse",
        "omniscience_oasis": "🔮 Oasis d'Omniscience",

        # House Descriptions - Tier 1 - French
        "desc_ranch": "Niveau unique tentaculaire",
        "desc_colonial": "Style américain classique",
        "desc_victorian": "Maison d'époque ornée",
        "desc_farmhouse": "Maison familiale rurale",
        "desc_craftsman": "Beauté artisanale",
        "desc_tudor": "Design d'inspiration médiévale",
        "desc_mediterranean": "Élégance côtière",
        "desc_modern": "Design contemporain",
        "desc_split_level": "Vie à plusieurs niveaux",
        "desc_cape_cod": "Charme de Nouvelle-Angleterre",
        "desc_log_home": "Vie en bois naturel",
        "desc_a_frame": "Architecture triangulaire",
        "desc_geodesic": "Sphère futuriste",
        "desc_earthship": "Habitation écologique",
        "desc_tiny_house": "Vie minimaliste",

        # Tier 2: Luxury House Descriptions - French
        "desc_chateau": "Maison château française",
        "desc_penthouse": "Luxe dans les hauteurs",
        "desc_beach_house": "Retraite en bord de mer",
        "desc_mountain_lodge": "Escapade alpine",
        "desc_lake_house": "Sérénité au bord de l'eau",
        "desc_ski_chalet": "Pays des merveilles hivernal",
        "desc_wine_estate": "Manoir de vignoble",
        "desc_horse_ranch": "Paradis équestre",
        "desc_golf_mansion": "Luxe en bord de parcours",
        "desc_yacht_club": "Élégance nautique",
        "desc_country_club": "Centre social d'élite",
        "desc_resort_villa": "Paradis tropical",
        "desc_fortress": "Forteresse imprenable",
        "desc_citadel": "Forteresse antique",
        "desc_keep": "Tour de pouvoir",

        # Tier 3: Magical House Descriptions - French
        "desc_wizard_tower": "Flèche mystique",
        "desc_enchanted_cottage": "Maison de conte de fées",
        "desc_crystal_palace": "Manoir de pierres précieuses",
        "desc_floating_castle": "Forteresse céleste",
        "desc_underwater_dome": "Sanctuaire aquatique",
        "desc_tree_mansion": "Palais de bois vivant",
        "desc_ice_palace": "Pays des merveilles gelé",
        "desc_fire_temple": "Sanctuaire flamboyant",
        "desc_wind_spire": "Tour aérienne",
        "desc_earth_dome": "Merveille géologique",
        "desc_shadow_keep": "Forteresse sombre",
        "desc_light_cathedral": "Temple radieux",
        "desc_time_tower": "Flèche temporelle",
        "desc_space_station": "Habitat orbital",
        "desc_dimension_gate": "Nexus de portail",
        "desc_void_citadel": "Forteresse du vide",
        "desc_dream_palace": "Royaume subconscient",
        "desc_nightmare_tower": "Incarnation de la peur",
        "desc_soul_sanctuary": "Demeure spirituelle",
        "desc_mind_maze": "Labyrinthe psychique",

        # Tier 4: Cosmic House Descriptions - French
        "desc_star_forge": "Atelier stellaire",
        "desc_galaxy_hub": "Centre cosmique",
        "desc_nebula_nest": "Maison de poussière d'étoiles",
        "desc_black_hole_base": "Puits gravitationnel",
        "desc_quasar_quarters": "Phare d'énergie",
        "desc_pulsar_palace": "Maison d'étoile tournante",
        "desc_supernova_suite": "Demeure explosive",
        "desc_wormhole_way": "Tunnel espace-temps",
        "desc_multiverse_manor": "Nexus de réalité",
        "desc_infinity_isle": "Étendue sans fin",
        "desc_eternity_estate": "Royaume intemporel",
        "desc_omnipotent_oasis": "Refuge tout-puissant",
        "desc_transcendent_tower": "Au-delà de la réalité",
        "desc_absolute_abode": "Demeure parfaite",
        "desc_divine_domain": "Résidence divine",
        "desc_celestial_citadel": "Forteresse céleste",
        "desc_seraphim_sanctuary": "Havre angélique",
        "desc_archangel_arcade": "Divertissement divin",
        "desc_cherub_chamber": "Demeure innocente",
        "desc_throne_room": "Siège du pouvoir",

        # Tier 5: Ultimate House Descriptions - French
        "desc_creation_core": "Centre de genèse",
        "desc_destruction_dome": "Centre d'apocalypse",
        "desc_balance_bastion": "Forteresse d'équilibre",
        "desc_chaos_castle": "Palais du désordre",
        "desc_order_observatory": "Flèche de structure",
        "desc_fate_fortress": "Demeure du destin",
        "desc_luck_lodge": "Maison de la fortune",
        "desc_karma_keep": "Justice cosmique",
        "desc_dharma_dome": "Refuge vertueux",
        "desc_nirvana_nest": "Demeure éclairée",
        "desc_samsara_suite": "Sanctuaire du cycle",
        "desc_moksha_manor": "Pavillon de libération",
        "desc_brahman_base": "Unité universelle",
        "desc_atman_abode": "Essence de l'âme",
        "desc_consciousness_core": "Centre de conscience",
        "desc_existence_estate": "L'être lui-même",
        "desc_reality_realm": "Domaine de vérité",
        "desc_truth_tower": "Connaissance absolue",
        "desc_wisdom_way": "Sanctuaire du sage",
        "desc_omniscience_oasis": "Demeure omnisciente",

        # Minigame Translations - French
        "minigame1_title": "🎮 DÉFI DE CLIC",
        "minigame1_button": "🎮 Défi de Clic",
        "minigame1_instructions": "Cliquez sur le bouton autant de fois que possible en 10 secondes !\nGagnez des pièces bonus MASSIVES pour votre score.",
        "minigame1_click_button": "CLIQUEZ-MOI !",
        "minigame1_score": "Score : {}",
        "minigame1_time": "Temps : {}s",
        "minigame1_result": "Temps écoulé !\nVous avez marqué {} !\nVous avez gagné {:,} pièces !\nLe minijeu sera disponible à nouveau dans 10 minutes.",

        "minigame2_title": "🎯 DÉFI DE VITESSE",
        "minigame2_button": "🎯 Défi de Vitesse",
        "minigame2_instructions": "Cliquez aussi vite que possible en 5 secondes !\nLa vitesse est tout dans ce défi.",
        "minigame2_click_button": "CLIC RAPIDE !",
        "minigame2_score": "Score de Vitesse : {}",
        "minigame2_time": "Temps : {}s",
        "minigame2_result": "Temps écoulé !\nScore de Vitesse : {} !\nVous avez gagné {:,} pièces !\nDéfi de Vitesse disponible à nouveau dans 10 minutes.",

        "minigame3_title": "⚡ CLIQUEUR DIVIN",
        "minigame3_button": "⚡ Cliqueur Divin",
        "minigame3_instructions": "Cliquez sur le bouton autant de fois que possible en 10 secondes !\nGagnez des pièces bonus MASSIVES pour votre score.",
        "minigame3_click_button": "CLIQUEZ-MOI !",
        "minigame3_score": "Score : {}",
        "minigame3_time": "Temps : {}s",
        "minigame3_result": "Temps écoulé !\nVous avez marqué {} !\nVous avez gagné {:,} pièces !\nCliqueur Divin disponible à nouveau dans 10 minutes.",

        "cooldown": "Temps de Recharge",
        "return_to_game": "← Retour au Jeu",

        # Multipliers
        "permanent_power": "Puissance Permanente +{}%",
        "increases_power": "Augmente la puissance de clic de {}%",
        "doubles_power": "Double votre puissance de clic de base",

        # Houses
        "level": "Niveau",
        "upgrade": "Améliorer",
        "max_level": "NIVEAU MAX",

        # Achievements
        "achievements": "🏆 SUCCÈS",
        "achievement_unlocked": "Succès Débloqué !",
        "close": "Fermer",
        "total": "Total",
        "upgrades": "Améliorations",
        "houses": "Maisons",
        "levels": "Niveaux",
        "house_levels": "Niveaux de Maisons",
        "filter": "🔍 Filtrer :",
        "show_only_unlocked": "Afficher seulement les débloqués",
        "all_achievements": "Tous les Succès",
        "upgrade_achievements": "Succès d'Améliorations",
        "house_achievements": "Succès de Maisons",
        "level_achievements": "Succès de Niveaux",
        "house_level_achievements": "Succès de Niveaux de Maisons",
        "page": "Page",
        "of": "de",
        "total_items": "total",
        "return_to_game": "Retour au Jeu",
        "unlocked": "DÉBLOQUÉ",
        "locked": "VERROUILLÉ",
        "first_purchase": "⚡ Premier Achat",
        "first_build": "🏠 Première Construction",
        "upgrade_levels": "⭐ Niveaux d'Améliorations",
        "house_levels_tab": "🏰 Niveaux de Maisons",
        "requirement": "Exigence",
        "purchase": "Acheter",

        # Achievement Names
        "ach_first_steps": "🎯 Premiers Pas",
        "ach_lucky_beginner": "🍀 Débutant Chanceux",
        "ach_midas_touch": "✨ Toucher de Midas",
        "ach_unbreakable": "💎 Incassable",
        "ach_cosmic_awakening": "🌌 Éveil Cosmique",
        "ach_infinity_master": "♾️ Maître de l'Infini",
        "ach_speed_demon": "⚡ Démon de Vitesse",
        "ach_lightning_lord": "⚡ Seigneur de la Foudre",
        "ach_cyber_enhanced": "🤖 Amélioré Cybernétique",
        "ach_quantum_master": "🌌 Maître Quantique",

        # Achievement Descriptions
        "ach_desc_first_steps": "Acheté votre première amélioration de clic",
        "ach_desc_lucky_beginner": "Amélioré votre chance avec le clic",
        "ach_desc_midas_touch": "Tout ce que vous touchez devient précieux",
        "ach_desc_unbreakable": "Atteint une force de clic incassable",
        "ach_desc_cosmic_awakening": "Exploité la puissance de l'univers",
        "ach_desc_infinity_master": "Transcendé les limites mortelles du clic",
        "ach_desc_speed_demon": "Suralimenté la vitesse de vos doigts",
        "ach_desc_lightning_lord": "Réagir plus vite que la lumière elle-même",
        "ach_desc_cyber_enhanced": "Atteint une précision mécanique",
        "ach_desc_quantum_master": "Cliquer à travers plusieurs réalités",

        # More Achievement Names
        "ach_neural_interface": "🧠 Interface Neurale",
        "ach_bionic_arms": "🦾 Bras Bioniques",
        "ach_time_manipulation": "⏰ Manipulation du Temps",
        "ach_reality_bender": "🌀 Plieur de Réalité",
        "ach_dimension_walker": "🚪 Marcheur de Dimensions",
        "ach_multiverse_tapper": "🌌 Tapeur de Multivers",
        "ach_god_mode": "👑 Mode Dieu",
        "ach_universe_creator": "🌟 Créateur d'Univers",

        # More Achievement Descriptions
        "ach_desc_neural_interface": "Connexion directe cerveau-clic réalisée",
        "ach_desc_bionic_arms": "Amélioration de force robotique acquise",
        "ach_desc_time_manipulation": "Plié le temps à votre volonté de clic",
        "ach_desc_reality_bender": "Déformé la réalité à chaque clic",
        "ach_desc_dimension_walker": "Cliqué à travers les dimensions",
        "ach_desc_multiverse_tapper": "Tapé des univers infinis",
        "ach_desc_god_mode": "Pouvoirs de clic divins débloqués",
        "ach_desc_universe_creator": "Donner naissance à de nouveaux mondes avec des clics",

        # Complete Achievement Names - French
        "ach_omnipotent_clicker": "🔮 Cliqueur Omnipotent",
        "ach_transcendent_being": "✨ Être Transcendant",
        "ach_abstract_entity": "👻 Entité Abstraite",
        "ach_concept_manipulator": "💭 Manipulateur de Concepts",
        "ach_logic_defier": "🚫 Briseur de Logique",
        "ach_mathematics_breaker": "🔢 Destructeur de Mathématiques",
        "ach_infinity_surpasser": "♾️ Dépasseur d'Infini",
        "ach_beyond_comprehension": "🌫️ Incompréhensible",
        "ach_absolute_clicking": "⭐ Maîtrise Parfaite",
        "ach_paradox_wielder": "🔄 Maître des Paradoxes",
        "ach_singularity_master": "⚫ Seigneur de Singularité",
        "ach_existence_controller": "🎭 Contrôleur d'Existence",
        "ach_final_evolution": "🏆 Forme Ultime",

        # Complete Achievement Descriptions - French
        "ach_desc_omnipotent_clicker": "Force de clic tout-puissante libérée",
        "ach_desc_transcendent_being": "Au-delà de la compréhension mortelle",
        "ach_desc_abstract_entity": "Exister comme concept de clic pur",
        "ach_desc_concept_manipulator": "Contrôler l'idée du clic",
        "ach_desc_logic_defier": "Brisé les règles de la réalité",
        "ach_desc_mathematics_breaker": "Fracassé les limites mathématiques",
        "ach_desc_infinity_surpasser": "Dépassé le pouvoir infini",
        "ach_desc_beyond_comprehension": "Force de clic incompréhensible",
        "ach_desc_absolute_clicking": "Maîtrise parfaite du clic atteinte",
        "ach_desc_paradox_wielder": "Embrassé les contradictions impossibles",
        "ach_desc_singularity_master": "Contrôlé le point ultime",
        "ach_desc_existence_controller": "Maître de tout ce qui est",
        "ach_desc_final_evolution": "L'évolution ultime du clic",

        # Achievement Interface - French
        "achievements": "🏆 Succès",
        "achievements_title": "🏆 SUCCÈS",
        "total_progress": "Progression Totale",
        "upgrade_achievements": "Succès d'Améliorations",
        "house_achievements": "Succès de Maisons",
        "level_achievements": "Succès de Niveaux",
        "house_level_achievements": "Succès de Niveaux de Maisons",
        "search_achievements": "Rechercher des succès...",
        "show_unlocked_only": "Afficher seulement les débloqués",
        "upgrades_tab": "🎯 Améliorations",
        "houses_tab": "🏠 Maisons",
        "upgrade_levels": "⭐ Niveaux d'Améliorations",
        "house_levels_tab": "🏰 Niveaux de Maisons",
        "requirement": "Exigence",
        "unlocked_on": "Débloqué le",
        "not_unlocked": "Non débloqué",
        "page": "Page",
        "of": "de",
        "previous": "Précédent",
        "next": "Suivant",
        "no_achievements_found": "Aucun succès trouvé",
        "build_requirement": "Exigence : Construire {}",
        "level_requirement": "Exigence : Atteindre le niveau {} avec {}",
        "house_level_requirement": "Exigence : Améliorer {} au niveau {}",
        "levels": "Niveaux",
        "house_levels": "Niveaux de Maisons",
        "total": "Total",
        "filter": "Filtrer :",
        "total_items": "éléments",

        # House Management Interface
        "house_management": "🏠 GESTION DES MAISONS",
        "coins": "Pièces",
        "house_bonus": "Bonus de Maison",
        "power": "Puissance",
        "level": "Niveau",
        "next": "Suivant",
        "cost_increases": "Le coût augmente de",
        "per_level": "par niveau",
        "upgrade": "Améliorer",
        "buy": "Acheter",

        # House Names
        "cottage": "🏠 Chaumière",
        "cabin": "🏘️ Cabane",
        "bungalow": "🏡 Bungalow",
        "townhouse": "🏘️ Maison de Ville",
        "duplex": "🏠 Duplex",
        "villa": "🏛️ Villa",
        "mansion": "🏰 Manoir",
        "estate": "🏞️ Domaine",
        "castle": "🏰 Château",
        "palace": "🏰 Palais",

        # House Descriptions
        "desc_cabin": "Retraite rustique en bois",
        "desc_bungalow": "Confort de plain-pied",
        "desc_townhouse": "Espace de vie urbain",
        "desc_duplex": "Habitation bifamiliale",
        "desc_estate": "Propriété de luxe tentaculaire",

        # More House Descriptions - Tier 1
        "desc_ranch": "Niveau unique tentaculaire",
        "desc_colonial": "Style américain classique",
        "desc_victorian": "Maison d'époque ornée",
        "desc_farmhouse": "Maison familiale rurale",
        "desc_craftsman": "Beauté artisanale",
        "desc_tudor": "Design d'inspiration médiévale",
        "desc_mediterranean": "Élégance côtière",
        "desc_modern": "Design contemporain",
        "desc_split_level": "Vie à plusieurs niveaux",
        "desc_cape_cod": "Charme de Nouvelle-Angleterre",
        "desc_log_home": "Vie en bois naturel",
        "desc_a_frame": "Architecture triangulaire",
        "desc_geodesic": "Sphère futuriste",
        "desc_earthship": "Habitation écologique",
        "desc_tiny_house": "Vie minimaliste",

        # Tier 2: Luxury House Descriptions
        "desc_chateau": "Maison château française",
        "desc_penthouse": "Luxe dans les hauteurs",
        "desc_beach_house": "Retraite en bord de mer",
        "desc_mountain_lodge": "Escapade alpine",
        "desc_lake_house": "Sérénité au bord de l'eau",
        "desc_ski_chalet": "Pays des merveilles hivernal",
        "desc_wine_estate": "Manoir de vignoble",
        "desc_horse_ranch": "Paradis équestre",
        "desc_golf_mansion": "Luxe en bord de parcours",
        "desc_yacht_club": "Élégance nautique",
        "desc_country_club": "Centre social d'élite",
        "desc_resort_villa": "Paradis tropical",
        "desc_fortress": "Forteresse imprenable",
        "desc_citadel": "Forteresse antique",
        "desc_keep": "Tour de pouvoir",

        # Tier 3: Magical House Descriptions
        "desc_wizard_tower": "Flèche mystique",
        "desc_enchanted_cottage": "Maison de conte de fées",
        "desc_crystal_palace": "Manoir de pierres précieuses",
        "desc_floating_castle": "Forteresse céleste",
        "desc_underwater_dome": "Sanctuaire aquatique",
        "desc_tree_mansion": "Palais de bois vivant",
        "desc_ice_palace": "Pays des merveilles gelé",
        "desc_fire_temple": "Sanctuaire flamboyant",
        "desc_wind_spire": "Tour aérienne",
        "desc_earth_dome": "Merveille géologique",
        "desc_shadow_keep": "Forteresse sombre",
        "desc_light_cathedral": "Temple radieux",
        "desc_time_tower": "Flèche temporelle",
        "desc_space_station": "Habitat orbital",
        "desc_dimension_gate": "Nexus de portail",
        "desc_void_citadel": "Forteresse du vide",
        "desc_dream_palace": "Royaume subconscient",
        "desc_nightmare_tower": "Incarnation de la peur",
        "desc_soul_sanctuary": "Demeure spirituelle",
        "desc_mind_maze": "Labyrinthe psychique",

        # Tier 4: Cosmic House Descriptions
        "desc_star_forge": "Atelier stellaire",
        "desc_galaxy_hub": "Centre cosmique",
        "desc_nebula_nest": "Maison de poussière d'étoiles",
        "desc_black_hole_base": "Puits gravitationnel",
        "desc_quasar_quarters": "Phare d'énergie",
        "desc_pulsar_palace": "Maison d'étoile tournante",
        "desc_supernova_suite": "Demeure explosive",
        "desc_wormhole_way": "Tunnel espace-temps",
        "desc_multiverse_manor": "Nexus de réalité",
        "desc_infinity_isle": "Étendue sans fin",
        "desc_eternity_estate": "Royaume intemporel",
        "desc_omnipotent_oasis": "Refuge tout-puissant",
        "desc_transcendent_tower": "Au-delà de la réalité",
        "desc_absolute_abode": "Demeure parfaite",
        "desc_divine_domain": "Résidence divine",
        "desc_celestial_citadel": "Forteresse céleste",
        "desc_seraphim_sanctuary": "Havre angélique",
        "desc_archangel_arcade": "Divertissement divin",
        "desc_cherub_chamber": "Demeure innocente",
        "desc_throne_room": "Siège du pouvoir",

        # Tier 5: Ultimate House Descriptions
        "desc_creation_core": "Centre de genèse",
        "desc_destruction_dome": "Centre d'apocalypse",
        "desc_balance_bastion": "Forteresse d'équilibre",
        "desc_chaos_castle": "Palais du désordre",
        "desc_order_observatory": "Flèche de structure",
        "desc_fate_fortress": "Demeure du destin",
        "desc_luck_lodge": "Maison de la fortune",
        "desc_karma_keep": "Justice cosmique",
        "desc_dharma_dome": "Refuge vertueux",
        "desc_nirvana_nest": "Demeure éclairée",
        "desc_samsara_suite": "Sanctuaire du cycle",
        "desc_moksha_manor": "Pavillon de libération",
        "desc_brahman_base": "Unité universelle",
        "desc_atman_abode": "Essence de l'âme",
        "desc_consciousness_core": "Centre de conscience",
        "desc_existence_estate": "L'être lui-même",
        "desc_reality_realm": "Domaine de vérité",
        "desc_truth_tower": "Connaissance absolue",
        "desc_wisdom_way": "Sanctuaire du sage",
        "desc_omniscience_oasis": "Demeure omnisciente",

        # Minigames
        "minigame": "Mini-jeu",
        "speed_clicking": "Clic Rapide",
        "memory_game": "Jeu de Mémoire",
        "reaction_time": "Temps de Réaction",

        # Notifications
        "language_selected": "Langue : Français",
        "not_enough_coins": "Pas assez de pièces !",
        "purchased_item": "Acheté {} pour {:,} pièces !",
        "status_purchased": "✅ ACHETÉ",

        # Menu options
        "emergency_exit": "Sortie d'Urgence",
        "save_game": "Sauvegarder",
        "load_game": "Charger",

        # Upgrades
        "more_clicks": "⚡ Plus de Clics",
        "lucky_fingers": "🍀 Doigts Chanceux",
        "golden_touch": "✨ Toucher Doré",
        "diamond_hands": "💎 Mains de Diamant",
        "cosmic_power": "🌌 Puissance Cosmique",
        "infinity_clicker": "♾️ Cliqueur Infini",
        "turbo_fingers": "⚡ Doigts Turbo",
        "lightning_reflexes": "⚡ Réflexes Éclair",
        "cyber_enhancement": "🤖 Amélioration Cyber",
        "quantum_clicking": "⚛️ Clic Quantique",
        "neural_interface": "🧠 Interface Neurale",
        "bionic_arms": "🦾 Bras Bioniques",
        "time_manipulation": "⏰ Manipulation du Temps",
        "reality_bender": "🌀 Plieur de Réalité",
        "dimension_walker": "🚪 Marcheur Dimensionnel",
        "multiverse_tapper": "🌌 Tapeur Multiversel",
        "god_mode": "👑 Mode Dieu",
        "universe_creator": "🌟 Créateur d'Univers",
        "omnipotent_clicker": "🔮 Cliqueur Omnipotent",
        "transcendent_being": "✨ Être Transcendant",
        "abstract_entity": "👻 Entité Abstraite",
        "concept_manipulator": "💭 Manipulateur de Concepts",
        "logic_defier": "🚫 Défieur de Logique",
        "mathematics_breaker": "🔢 Briseur de Mathématiques",
        "infinity_surpasser": "♾️ Dépasseur d'Infini",
        "beyond_comprehension": "🌫️ Au-delà de la Compréhension",
        "absolute_clicking": "⭐ Clic Absolu",
        "paradox_wielder": "🔄 Manieur de Paradoxes",
        "singularity_master": "⚫ Maître de Singularité",
        "existence_controller": "🎭 Contrôleur d'Existence",
        "final_evolution": "🏆 Évolution Finale",

        # Houses
        "small_house": "Petite Maison",
        "cottage": "Chaumière",
        "villa": "Villa",
        "mansion": "Manoir",
        "castle": "Château",
        "palace": "Palais",
        "skyscraper": "Gratte-ciel",
        "space_station": "Station Spatiale",
        "moon_base": "Base Lunaire",
        "mars_colony": "Colonie Martienne",

        # Auto Clickers
        "basic_clicker": "Cliqueur Auto Basique",
        "fast_clicker": "Cliqueur Auto Rapide",
        "turbo_clicker": "Cliqueur Auto Turbo",
        "mega_clicker": "Cliqueur Auto Méga",
        "ultra_clicker": "Cliqueur Auto Ultra",
        "quantum_clicker": "Cliqueur Auto Quantique",
        "cosmic_clicker": "Cliqueur Auto Cosmique",
        "divine_clicker": "Cliqueur Auto Divin",
        "infinity_auto_clicker": "Cliqueur Auto Infini",
        "omnipotent_auto_clicker": "Cliqueur Auto Omnipotent",

        # Upgrade Descriptions
        "desc_more_clicks": "Amélioration de base de la puissance de clic",
        "desc_lucky_fingers": "Doublez votre chance à chaque clic",
        "desc_golden_touch": "Tout ce que vous touchez devient précieux",
        "desc_diamond_hands": "Force de clic incassable",
        "desc_cosmic_power": "Exploitez la puissance de l'univers",
        "desc_infinity_clicker": "Transcendez les limites mortelles du clic",
        "desc_turbo_fingers": "Vitesse de doigts suralimentée",
        "desc_lightning_reflexes": "Réagissez plus vite que la lumière",
        "desc_cyber_enhancement": "Clic de précision mécanique",
        "desc_quantum_clicking": "Cliquez sur plusieurs réalités à la fois",
        "desc_neural_interface": "Connexion directe cerveau-clic",
        "desc_bionic_arms": "Amélioration de force robotique",
        "desc_time_manipulation": "Pliez le temps à votre volonté de clic",
        "desc_reality_bender": "Déformez la réalité à chaque clic",
        "desc_dimension_walker": "Cliquez à travers les dimensions",
        "desc_multiverse_tapper": "Tapez des univers infinis",
        "desc_god_mode": "Pouvoirs de clic divins",
        "desc_universe_creator": "Donnez naissance à de nouveaux mondes avec des clics",
        "desc_omnipotent_clicker": "Force de clic toute-puissante",
        "desc_transcendent_being": "Au-delà de la compréhension mortelle",
        "desc_abstract_entity": "Existez comme concept de clic pur",
        "desc_concept_manipulator": "Contrôlez l'idée du clic",
        "desc_logic_defier": "Brisez les règles de la réalité",
        "desc_mathematics_breaker": "Brisez les limites mathématiques",
        "desc_infinity_surpasser": "Allez au-delà de la puissance infinie",
        "desc_beyond_comprehension": "Force de clic incompréhensible",
        "desc_absolute_clicking": "Maîtrise parfaite du clic",
        "desc_paradox_wielder": "Embrassez les contradictions impossibles",
        "desc_singularity_master": "Contrôlez le point ultime",
        "desc_existence_controller": "Maître de tout ce qui est",
        "desc_final_evolution": "La forme ultime de clic",

        # House Descriptions
        "desc_small_house": "Un début modeste pour votre empire immobilier",
        "desc_cottage": "Demeure de campagne confortable avec du charme",
        "desc_villa": "Résidence élégante avec des équipements de luxe",
        "desc_mansion": "Grand domaine montrant votre richesse",
        "desc_castle": "Forteresse médiévale de pouvoir et de prestige",
        "desc_palace": "Résidence royale digne de la royauté du clic",
        "desc_skyscraper": "Monument imposant de votre succès",
        "desc_space_station": "Avant-poste orbital parmi les étoiles",
        "desc_moon_base": "Installation lunaire pour l'expansion cosmique",
        "desc_mars_colony": "Colonie de la planète rouge pour le cliqueur ultime",

        # Auto Clicker Descriptions
        "desc_basic_clicker": "Clique 1 fois par seconde",
        "desc_fast_clicker": "Clique 2 fois par seconde",
        "desc_turbo_clicker": "Clique 5 fois par seconde",
        "desc_mega_clicker": "Clique 10 fois par seconde",
        "desc_ultra_clicker": "Clique 20 fois par seconde",
        "desc_quantum_clicker": "Clique 50 fois par seconde",
        "desc_cosmic_clicker": "Clique 100 fois par seconde",
        "desc_divine_clicker": "Clique 200 fois par seconde",
        "desc_infinite_clicker": "Clique 500 fois par seconde",
        "desc_omnipotent_clicker": "Clique 1000 fois par seconde",

        # Auto Clicker Interface
        "auto_clicker_status": "🔧 Statut du Système de Cliqueur Auto",
        "status": "Statut",
        "active_clickers": "Cliqueurs Actifs",
        "running": "En Marche",
        "stopped": "Arrêté",
        "test_auto_clicker": "🧪 Tester le Système de Cliqueur Auto"
    }
}

def get_text(key, *args):
    """Get translated text for the current language"""
    global current_language

    # Ensure we have a valid language
    if current_language not in translations:
        current_language = "en"

    # Get the translation directly from the correct language dictionary
    if current_language == "en":
        # Get from English dictionary
        text = translations["en"].get(key, key)
    elif current_language == "fr":
        # Get from French dictionary
        text = translations["fr"].get(key, key)
    else:
        # Fallback to English
        text = translations["en"].get(key, key)

    if args:
        return text.format(*args)
    return text

def set_language(lang):
    """Set the current language and refresh all displays"""
    global current_language
    current_language = lang
    refresh_all_text()

def refresh_all_text():
    """Refresh all text elements with current language"""
    # Update main interface if it exists
    if 'currency_label' in globals() and currency_label:
        currency_label.config(text=f"💰 {currency:,} {get_text('coins')}")

    if 'power_label' in globals() and power_label:
        update_power_display()

    if 'total_clicks_label' in globals() and total_clicks_label:
        total_clicks_label.config(text=f"🖱️ {get_text('total_clicks')}: {total_clicks:,}")

    # Update button texts if they exist
    update_button_texts()

    # Update main menu if visible
    update_main_menu_text()

    # Refresh house management window if open
    refresh_house_management_window()

def refresh_house_management_window():
    """Refresh house management window if it's open"""
    # This will be called when language changes to refresh house displays
    # The house management window will automatically use the new language
    # when it's reopened or when get_text() is called
    pass

def update_power_display():
    """Update power display with current language"""
    if not power_label:
        return

    base_power = click_power + house_bonus_power
    effective_power = get_effective_click_power()

    if total_multiplier_bonus > 0:
        multiplier_percent = int(total_multiplier_bonus * 100)
        if house_bonus_power > 0:
            power_label.config(text=f"⚡ {get_text('power')}: {click_power} + {house_bonus_power} = {base_power} × {1.0 + total_multiplier_bonus:.2f} (+{multiplier_percent}%) = {effective_power} {get_text('per_click')}")
        else:
            power_label.config(text=f"⚡ {get_text('power')}: {click_power} × {1.0 + total_multiplier_bonus:.2f} (+{multiplier_percent}%) = {effective_power} {get_text('per_click')}")
    else:
        if house_bonus_power > 0:
            power_label.config(text=f"⚡ {get_text('power')}: {click_power} + {house_bonus_power} = {base_power} {get_text('per_click')}")
        else:
            power_label.config(text=f"⚡ {get_text('power')}: {click_power} {get_text('per_click')}")

def update_button_texts():
    """Update button texts with current language"""
    # Refresh current shop if open to update all shop elements
    if current_interface == "shop" and shop_switch_category_func:
        refresh_current_shop_tab()

def update_main_menu_text():
    """Update main menu text elements"""
    try:
        if 'title_label' in globals() and title_label and title_label.winfo_exists():
            title_label.config(text=get_text("title"))
        if 'subtitle_label' in globals() and subtitle_label and subtitle_label.winfo_exists():
            subtitle_label.config(text=get_text("subtitle"))
        if 'play_button' in globals() and play_button and play_button.winfo_exists():
            play_button.config(text=get_text("start_button"))
        if 'instructions' in globals() and instructions and instructions.winfo_exists():
            instructions.config(text=get_text("exit_instruction"))
    except:
        pass

def get_achievement_configs():
    """Get achievement configurations with current language translations"""
    return [
        ("more_clicks", get_text("ach_first_steps"), get_text("ach_desc_first_steps"), get_text("more_clicks")),
        ("lucky_fingers", get_text("ach_lucky_beginner"), get_text("ach_desc_lucky_beginner"), get_text("lucky_fingers")),
        ("golden_touch", get_text("ach_midas_touch"), get_text("ach_desc_midas_touch"), get_text("golden_touch")),
        ("diamond_hands", get_text("ach_unbreakable"), get_text("ach_desc_unbreakable"), get_text("diamond_hands")),
        ("cosmic_power", get_text("ach_cosmic_awakening"), get_text("ach_desc_cosmic_awakening"), get_text("cosmic_power")),
        ("infinity_clicker", get_text("ach_infinity_master"), get_text("ach_desc_infinity_master"), get_text("infinity_clicker")),
        ("turbo_fingers", get_text("ach_speed_demon"), get_text("ach_desc_speed_demon"), get_text("turbo_fingers")),
        ("lightning_reflexes", get_text("ach_lightning_lord"), get_text("ach_desc_lightning_lord"), get_text("lightning_reflexes")),
        ("cyber_enhancement", get_text("ach_cyber_enhanced"), get_text("ach_desc_cyber_enhanced"), get_text("cyber_enhancement")),
        ("quantum_clicking", get_text("ach_quantum_master"), get_text("ach_desc_quantum_master"), get_text("quantum_clicking")),
        ("neural_interface", get_text("ach_neural_interface"), get_text("ach_desc_neural_interface"), get_text("neural_interface")),
        ("bionic_arms", get_text("ach_bionic_arms"), get_text("ach_desc_bionic_arms"), get_text("bionic_arms")),
        ("time_manipulation", get_text("ach_time_manipulation"), get_text("ach_desc_time_manipulation"), get_text("time_manipulation")),
        ("reality_bender", get_text("ach_reality_bender"), get_text("ach_desc_reality_bender"), get_text("reality_bender")),
        ("dimension_walker", get_text("ach_dimension_walker"), get_text("ach_desc_dimension_walker"), get_text("dimension_walker")),
        ("multiverse_tapper", get_text("ach_multiverse_tapper"), get_text("ach_desc_multiverse_tapper"), get_text("multiverse_tapper")),
        ("god_mode", get_text("ach_god_mode"), get_text("ach_desc_god_mode"), get_text("god_mode")),
        ("universe_creator", get_text("ach_universe_creator"), get_text("ach_desc_universe_creator"), get_text("universe_creator")),
    ]

# Static achievement configurations for initialization
achievement_configs_static = [
    ("more_clicks", "🎯 First Steps", "Purchased your first clicking upgrade", "⚡ More Clicks"),
    ("lucky_fingers", "🍀 Lucky Beginner", "Enhanced your luck with clicking", "🍀 Lucky Fingers"),
    ("golden_touch", "✨ Midas Touch", "Everything you touch turns valuable", "✨ Golden Touch"),
    ("diamond_hands", "💎 Unbreakable", "Achieved unbreakable clicking strength", "💎 Diamond Hands"),
    ("cosmic_power", "🌌 Cosmic Awakening", "Harnessed the power of the universe", "🌌 Cosmic Power"),
    ("infinity_clicker", "♾️ Transcendent", "Transcended mortal clicking limits", "♾️ Infinity Clicker"),
    ("turbo_fingers", "⚡ Speed Demon", "Achieved supercharged finger speed", "⚡ Turbo Fingers"),
    ("lightning_reflexes", "⚡ Lightning Fast", "React faster than light itself", "⚡ Lightning Reflexes"),
    ("cyber_enhancement", "🤖 Cybernetic", "Achieved mechanical precision clicking", "🤖 Cyber Enhancement"),
    ("quantum_clicking", "⚛️ Quantum Leap", "Click multiple realities at once", "⚛️ Quantum Clicking"),
    ("neural_interface", "🧠 Mind Meld", "Direct brain-to-click connection established", "🧠 Neural Interface"),
    ("bionic_arms", "🦾 Bionic Warrior", "Robotic strength enhancement achieved", "🦾 Bionic Arms"),
    ("time_manipulation", "⏰ Time Master", "Bent time to your clicking will", "⏰ Time Manipulation"),
    ("reality_bender", "🌀 Reality Shaper", "Warped reality with each click", "🌀 Reality Bender"),
    ("dimension_walker", "🚪 Dimensional", "Clicked across dimensions", "🚪 Dimension Walker"),
    ("multiverse_tapper", "🌌 Multiverse Master", "Tapped infinite universes", "🌌 Multiverse Tapper"),
    ("god_mode", "👑 Divine Ascension", "Achieved divine clicking powers", "👑 God Mode"),
    ("universe_creator", "🌟 Universe Maker", "Birth new worlds with clicks", "🌟 Universe Creator"),
    ("omnipotent_clicker", "🔮 Omnipotent", "All-powerful clicking force unleashed", "🔮 Omnipotent Clicker"),
    ("transcendent_being", "✨ Transcendent", "Beyond mortal comprehension", "✨ Transcendent Being"),
    ("abstract_entity", "👻 Abstract Form", "Exist as pure clicking concept", "👻 Abstract Entity"),
    ("concept_manipulator", "💭 Concept Master", "Control the idea of clicking", "💭 Concept Manipulator"),
    ("logic_defier", "🚫 Logic Breaker", "Broke the rules of reality", "🚫 Logic Defier"),
    ("mathematics_breaker", "🔢 Math Destroyer", "Shattered mathematical limits", "🔢 Mathematics Breaker"),
    ("infinity_surpasser", "♾️ Beyond Infinite", "Went beyond infinite power", "♾️ Infinity Surpasser"),
    ("beyond_comprehension", "🌫️ Incomprehensible", "Incomprehensible clicking force", "🌫️ Beyond Comprehension"),
    ("absolute_clicking", "⭐ Perfect Mastery", "Perfect clicking mastery achieved", "⭐ Absolute Clicking"),
    ("paradox_wielder", "🔄 Paradox Master", "Embraced impossible contradictions", "🔄 Paradox Wielder"),
    ("singularity_master", "⚫ Singularity Lord", "Controlled the ultimate point", "⚫ Singularity Master"),
    ("existence_controller", "🎭 Existence Master", "Master of all that is", "🎭 Existence Controller"),
    ("final_evolution", "🏆 Ultimate Form", "The ultimate clicking evolution", "🏆 Final Evolution")
]

# Initialize achievements dictionary
for upgrade_id, name, description, upgrade_name in achievement_configs_static:
    achievements[upgrade_id] = {
        'name': name,
        'description': description,
        'upgrade_name': upgrade_name,
        'unlocked': False,
        'unlock_time': None
    }

# House achievement configurations - one for each house
house_achievement_configs = [
    # Tier 1: Basic Houses (1-20)
    ("cottage", "🏠 First Home", "Built your very first home", "🏠 Cottage"),
    ("cabin", "🏘️ Rustic Living", "Embraced the rustic lifestyle", "🏘️ Cabin"),
    ("bungalow", "🏡 Comfort Seeker", "Found single-story comfort", "🏡 Bungalow"),
    ("townhouse", "🏘️ Urban Dweller", "Moved to urban living", "🏘️ Townhouse"),
    ("duplex", "🏠 Double Life", "Invested in dual living", "🏠 Duplex"),
    ("ranch", "🏡 Wide Open Spaces", "Sprawled across the land", "🏡 Ranch House"),
    ("colonial", "🏛️ Classic American", "Embraced classic style", "🏛️ Colonial"),
    ("victorian", "🏰 Ornate Beauty", "Appreciated ornate design", "🏰 Victorian"),
    ("farmhouse", "🚜 Rural Roots", "Connected with rural life", "🚜 Farmhouse"),
    ("craftsman", "🔨 Handcrafted", "Valued handcrafted beauty", "🔨 Craftsman"),
    ("tudor", "🏰 Medieval Inspired", "Embraced medieval design", "🏰 Tudor"),
    ("mediterranean", "🌴 Coastal Elegance", "Found coastal beauty", "🌴 Mediterranean"),
    ("modern", "🏢 Contemporary", "Embraced modern design", "🏢 Modern House"),
    ("split_level", "📐 Multi-Tier", "Mastered multi-level living", "📐 Split Level"),
    ("cape_cod", "⛵ New England", "Captured New England charm", "⛵ Cape Cod"),
    ("log_home", "🪵 Natural Wood", "Lived naturally with wood", "🪵 Log Home"),
    ("a_frame", "📐 Triangular", "Achieved triangular architecture", "📐 A-Frame"),
    ("geodesic", "🔮 Futuristic", "Built a futuristic sphere", "🔮 Geodesic Dome"),
    ("earthship", "🌍 Eco-Friendly", "Became eco-conscious", "🌍 Earthship"),
    ("tiny_house", "🏠 Minimalist", "Embraced minimalist living", "🏠 Tiny House"),

    # Tier 2: Luxury Houses (21-40)
    ("mansion", "🏰 Grand Estate", "Built your first mansion", "🏰 Mansion"),
    ("estate", "🏛️ Sprawling Luxury", "Achieved sprawling luxury", "🏛️ Estate"),
    ("villa", "🏖️ Mediterranean Luxury", "Luxurious Mediterranean style", "🏖️ Villa"),
    ("chateau", "🏰 French Castle", "Built a French castle", "🏰 Chateau"),
    ("palace", "👑 Royal Residence", "Achieved royal status", "👑 Palace"),
    ("penthouse", "🏙️ Sky High", "Reached sky-high luxury", "🏙️ Penthouse"),
    ("beach_house", "🏖️ Oceanfront", "Found oceanfront paradise", "🏖️ Beach House"),
    ("mountain_lodge", "🏔️ Alpine Getaway", "Escaped to the mountains", "🏔️ Mountain Lodge"),
    ("lake_house", "🏞️ Waterfront", "Achieved waterfront serenity", "🏞️ Lake House"),
    ("ski_chalet", "⛷️ Winter Wonderland", "Built a winter retreat", "⛷️ Ski Chalet"),
    ("wine_estate", "🍷 Vineyard", "Owned a vineyard mansion", "🍷 Wine Estate"),
    ("horse_ranch", "🐎 Equestrian", "Created equestrian paradise", "🐎 Horse Ranch"),
    ("golf_mansion", "⛳ Course-Side", "Built course-side luxury", "⛳ Golf Mansion"),
    ("yacht_club", "⛵ Nautical", "Achieved nautical elegance", "⛵ Yacht Club"),
    ("country_club", "🏌️ Elite Social", "Joined the elite", "🏌️ Country Club"),
    ("resort_villa", "🏝️ Tropical", "Found tropical paradise", "🏝️ Resort Villa"),
    ("castle", "🏰 Medieval Fortress", "Built a medieval fortress", "🏰 Castle"),
    ("fortress", "🛡️ Impregnable", "Created an impregnable stronghold", "🛡️ Fortress"),
    ("citadel", "🏛️ Ancient", "Built an ancient stronghold", "🏛️ Citadel"),
    ("keep", "🗼 Tower of Power", "Erected a tower of power", "🗼 Keep"),

    # Tier 3: Magical Houses (41-60)
    ("wizard_tower", "🧙 Mystical Spire", "Built a mystical spire", "🧙 Wizard Tower"),
    ("enchanted_cottage", "✨ Fairy Tale", "Created a fairy tale home", "✨ Enchanted Cottage"),
    ("crystal_palace", "💎 Gemstone", "Built a gemstone mansion", "💎 Crystal Palace"),
    ("floating_castle", "☁️ Sky-Bound", "Achieved sky-bound fortress", "☁️ Floating Castle"),
    ("underwater_dome", "🌊 Aquatic", "Created aquatic sanctuary", "🌊 Underwater Dome"),
    ("tree_mansion", "🌳 Living Wood", "Built with living wood", "🌳 Tree Mansion"),
    ("ice_palace", "❄️ Frozen", "Created frozen wonderland", "❄️ Ice Palace"),
    ("fire_temple", "🔥 Blazing", "Built blazing sanctuary", "🔥 Fire Temple"),
    ("wind_spire", "💨 Aerial", "Erected aerial tower", "💨 Wind Spire"),
    ("earth_dome", "🌍 Geological", "Created geological marvel", "🌍 Earth Dome"),
    ("shadow_keep", "🌑 Dark", "Built dark fortress", "🌑 Shadow Keep"),
    ("light_cathedral", "☀️ Radiant", "Created radiant temple", "☀️ Light Cathedral"),
    ("time_tower", "⏰ Temporal", "Built temporal spire", "⏰ Time Tower"),
    ("space_station", "🚀 Orbital", "Created orbital habitat", "🚀 Space Station"),
    ("dimension_gate", "🌀 Portal", "Built portal nexus", "🌀 Dimension Gate"),
    ("void_citadel", "🕳️ Emptiness", "Created emptiness fortress", "🕳️ Void Citadel"),
    ("dream_palace", "💭 Subconscious", "Built subconscious realm", "💭 Dream Palace"),
    ("nightmare_tower", "👹 Fear", "Erected fear incarnate", "👹 Nightmare Tower"),
    ("soul_sanctuary", "👻 Spirit", "Created spirit dwelling", "👻 Soul Sanctuary"),
    ("mind_maze", "🧠 Psychic", "Built psychic labyrinth", "🧠 Mind Maze"),

    # Tier 4: Cosmic Houses (61-80)
    ("star_forge", "⭐ Stellar", "Built stellar workshop", "⭐ Star Forge"),
    ("galaxy_hub", "🌌 Cosmic", "Created cosmic center", "🌌 Galaxy Hub"),
    ("nebula_nest", "🌠 Stardust", "Built stardust home", "🌠 Nebula Nest"),
    ("black_hole_base", "⚫ Gravity", "Created gravity well", "⚫ Black Hole Base"),
    ("quasar_quarters", "💫 Energy", "Built energy beacon", "💫 Quasar Quarters"),
    ("pulsar_palace", "🌟 Spinning Star", "Created spinning star home", "🌟 Pulsar Palace"),
    ("supernova_suite", "💥 Explosive", "Built explosive dwelling", "💥 Supernova Suite"),
    ("wormhole_way", "🕳️ Space-Time", "Created space-time tunnel", "🕳️ Wormhole Way"),
    ("multiverse_manor", "🌐 Reality", "Built reality nexus", "🌐 Multiverse Manor"),
    ("infinity_isle", "♾️ Endless", "Created endless expanse", "♾️ Infinity Isle"),
    ("eternity_estate", "⏳ Timeless", "Built timeless realm", "⏳ Eternity Estate"),
    ("omnipotent_oasis", "🔮 All-Powerful", "Created all-powerful refuge", "🔮 Omnipotent Oasis"),
    ("transcendent_tower", "✨ Beyond Reality", "Built beyond reality", "✨ Transcendent Tower"),
    ("absolute_abode", "⚡ Perfect", "Created perfect dwelling", "⚡ Absolute Abode"),
    ("divine_domain", "👑 Godly", "Built godly residence", "👑 Divine Domain"),
    ("celestial_citadel", "☁️ Heavenly", "Created heavenly fortress", "☁️ Celestial Citadel"),
    ("seraphim_sanctuary", "👼 Angelic", "Built angelic haven", "👼 Seraphim Sanctuary"),
    ("archangel_arcade", "😇 Divine", "Created divine entertainment", "😇 Archangel Arcade"),
    ("cherub_chamber", "👶 Innocent", "Built innocent dwelling", "👶 Cherub Chamber"),
    ("throne_room", "👑 Seat of Power", "Created seat of power", "👑 Throne Room"),

    # Tier 5: Ultimate Houses (81-100)
    ("creation_core", "🌟 Genesis", "Built genesis center", "🌟 Creation Core"),
    ("destruction_dome", "💥 Apocalypse", "Created apocalypse hub", "💥 Destruction Dome"),
    ("balance_bastion", "⚖️ Equilibrium", "Built equilibrium fortress", "⚖️ Balance Bastion"),
    ("chaos_castle", "🌪️ Disorder", "Created disorder palace", "🌪️ Chaos Castle"),
    ("order_observatory", "📐 Structure", "Built structure spire", "📐 Order Observatory"),
    ("fate_fortress", "🎭 Destiny", "Created destiny dwelling", "🎭 Fate Fortress"),
    ("luck_lodge", "🍀 Fortune", "Built fortune home", "🍀 Luck Lodge"),
    ("karma_keep", "☯️ Cosmic Justice", "Created cosmic justice", "☯️ Karma Keep"),
    ("dharma_dome", "🕉️ Righteous", "Built righteous refuge", "🕉️ Dharma Dome"),
    ("nirvana_nest", "🧘 Enlightened", "Created enlightened abode", "🧘 Nirvana Nest"),
    ("samsara_suite", "🔄 Cycle", "Built cycle sanctuary", "🔄 Samsara Suite"),
    ("moksha_manor", "🕊️ Liberation", "Created liberation lodge", "🕊️ Moksha Manor"),
    ("brahman_base", "🕉️ Universal", "Built universal unity", "🕉️ Brahman Base"),
    ("atman_abode", "👁️ Soul", "Created soul essence", "👁️ Atman Abode"),
    ("consciousness_core", "🧠 Awareness", "Built awareness center", "🧠 Consciousness Core"),
    ("existence_estate", "🌌 Being", "Created being itself", "🌌 Existence Estate"),
    ("reality_realm", "🌍 Truth", "Built truth domain", "🌍 Reality Realm"),
    ("truth_tower", "💡 Knowledge", "Created absolute knowledge", "💡 Truth Tower"),
    ("wisdom_way", "📚 Sage", "Built sage sanctuary", "📚 Wisdom Way"),
    ("omniscience_oasis", "🔮 All-Knowing", "Created all-knowing abode", "🔮 Omniscience Oasis")
]

# Initialize house achievements dictionary
for house_id, name, description, house_name in house_achievement_configs:
    house_achievements[house_id] = {
        'name': name,
        'description': description,
        'house_name': house_name,
        'unlocked': False,
        'unlock_time': None
    }

# Level-based achievement configurations for upgrades
level_milestones = [10, 25, 50, 100, 250, 500, 1000, 2500, 5000, 10000]
level_achievement_configs = []

# House level-based achievement configurations
house_level_milestones = [5, 10, 25, 50, 100, 250, 500, 1000]
house_level_achievement_configs = []

def get_house_configs():
    """Get house configurations with current language translations"""
    # For now, return the static configs with translated names where available
    # This ensures all 100 houses show up with proper pricing
    result = []
    for house_id, name, color, description, base_cost, base_power in house_configs_static:
        # Try to get translated name and description, fallback to original if not available
        translated_houses = [
            # Tier 1: Basic Houses
            "cottage", "cabin", "bungalow", "townhouse", "duplex", "villa", "mansion", "estate", "castle", "palace",
            "ranch", "colonial", "victorian", "farmhouse", "craftsman", "tudor", "mediterranean", "modern",
            "split_level", "cape_cod", "log_home", "a_frame", "geodesic", "earthship", "tiny_house",
            # Tier 2: Luxury Houses
            "chateau", "penthouse", "beach_house", "mountain_lodge", "lake_house", "ski_chalet", "wine_estate",
            "horse_ranch", "golf_mansion", "yacht_club", "country_club", "resort_villa", "fortress", "citadel", "keep",
            # Tier 3: Magical Houses
            "wizard_tower", "enchanted_cottage", "crystal_palace", "floating_castle", "underwater_dome", "tree_mansion",
            "ice_palace", "fire_temple", "wind_spire", "earth_dome", "shadow_keep", "light_cathedral", "time_tower",
            "space_station", "dimension_gate", "void_citadel", "dream_palace", "nightmare_tower", "soul_sanctuary", "mind_maze",
            # Tier 4: Cosmic Houses
            "star_forge", "galaxy_hub", "nebula_nest", "black_hole_base", "quasar_quarters", "pulsar_palace",
            "supernova_suite", "wormhole_way", "multiverse_manor", "infinity_isle", "eternity_estate", "omnipotent_oasis",
            "transcendent_tower", "absolute_abode", "divine_domain", "celestial_citadel", "seraphim_sanctuary",
            "archangel_arcade", "cherub_chamber", "throne_room",
            # Tier 5: Ultimate Houses
            "creation_core", "destruction_dome", "balance_bastion", "chaos_castle", "order_observatory", "fate_fortress",
            "luck_lodge", "karma_keep", "dharma_dome", "nirvana_nest", "samsara_suite", "moksha_manor", "brahman_base",
            "atman_abode", "consciousness_core", "existence_estate", "reality_realm", "truth_tower", "wisdom_way",
            "omniscience_oasis"
        ]
        try:
            translated_name = get_text(house_id) if house_id in translated_houses else name
            translated_desc = get_text(f"desc_{house_id}") if f"desc_{house_id}" in translations[current_language] else description
        except:
            translated_name = name
            translated_desc = description

        result.append((house_id, translated_name, color, translated_desc, base_cost, base_power))

    return result

# Static house configurations for initialization
house_configs_static = [
    # Tier 1: Basic Houses (1-20) - Early game, affordable with first few upgrades
    ("cottage", "🏠 Cottage", "#8B4513", "A cozy starter home", 25, 1),
    ("cabin", "🏘️ Cabin", "#A0522D", "Rustic wooden retreat", 50, 1),
    ("bungalow", "🏡 Bungalow", "#CD853F", "Single-story comfort", 100, 2),
    ("townhouse", "🏘️ Townhouse", "#DEB887", "Urban living space", 200, 2),
    ("duplex", "🏠 Duplex", "#F4A460", "Two-family dwelling", 400, 3),
    ("ranch", "🏡 Ranch House", "#D2691E", "Sprawling single level", 800, 3),
    ("colonial", "🏛️ Colonial", "#B8860B", "Classic American style", 1500, 4),
    ("victorian", "🏰 Victorian", "#DAA520", "Ornate period home", 3000, 4),
    ("farmhouse", "🚜 Farmhouse", "#BDB76B", "Rural family home", 5000, 5),
    ("craftsman", "🔨 Craftsman", "#9ACD32", "Handcrafted beauty", 8000, 5),
    ("tudor", "🏰 Tudor", "#6B8E23", "Medieval-inspired design", 12000, 6),
    ("mediterranean", "🌴 Mediterranean", "#808000", "Coastal elegance", 18000, 6),
    ("modern", "🏢 Modern House", "#556B2F", "Contemporary design", 25000, 7),
    ("split_level", "📐 Split Level", "#8FBC8F", "Multi-tier living", 35000, 7),
    ("cape_cod", "⛵ Cape Cod", "#90EE90", "New England charm", 50000, 8),
    ("log_home", "🪵 Log Home", "#98FB98", "Natural wood living", 70000, 8),
    ("a_frame", "📐 A-Frame", "#00FF7F", "Triangular architecture", 95000, 9),
    ("geodesic", "🔮 Geodesic Dome", "#00FA9A", "Futuristic sphere", 125000, 9),
    ("earthship", "🌍 Earthship", "#ADFF2F", "Eco-friendly dwelling", 160000, 10),
    ("tiny_house", "🏠 Tiny House", "#7FFF00", "Minimalist living", 200000, 10),

    # Tier 2: Luxury Houses (21-40) - Mid game, matches upgrade costs around 250k-2M
    ("mansion", "🏰 Mansion", "#32CD32", "Grand estate home", 250000, 12),
    ("estate", "🏛️ Estate", "#00FF00", "Sprawling luxury", 320000, 14),
    ("villa", "🏖️ Villa", "#7CFC00", "Mediterranean luxury", 400000, 16),
    ("chateau", "🏰 Chateau", "#ADFF2F", "French castle home", 500000, 18),
    ("palace", "👑 Palace", "#9ACD32", "Royal residence", 650000, 20),
    ("penthouse", "🏙️ Penthouse", "#8FBC8F", "Sky-high luxury", 800000, 22),
    ("beach_house", "🏖️ Beach House", "#90EE90", "Oceanfront retreat", 1000000, 24),
    ("mountain_lodge", "🏔️ Mountain Lodge", "#98FB98", "Alpine getaway", 1250000, 26),
    ("lake_house", "🏞️ Lake House", "#00FF7F", "Waterfront serenity", 1500000, 28),
    ("ski_chalet", "⛷️ Ski Chalet", "#00FA9A", "Winter wonderland", 1800000, 30),
    ("wine_estate", "🍷 Wine Estate", "#ADFF2F", "Vineyard mansion", 2200000, 32),
    ("horse_ranch", "🐎 Horse Ranch", "#7FFF00", "Equestrian paradise", 2700000, 34),
    ("golf_mansion", "⛳ Golf Mansion", "#32CD32", "Course-side luxury", 3300000, 36),
    ("yacht_club", "⛵ Yacht Club", "#00FF00", "Nautical elegance", 4000000, 38),
    ("country_club", "🏌️ Country Club", "#7CFC00", "Elite social hub", 4800000, 40),
    ("resort_villa", "🏝️ Resort Villa", "#ADFF2F", "Tropical paradise", 5800000, 42),
    ("castle", "🏰 Castle", "#9ACD32", "Medieval fortress", 7000000, 44),
    ("fortress", "🛡️ Fortress", "#8FBC8F", "Impregnable stronghold", 8500000, 46),
    ("citadel", "🏛️ Citadel", "#90EE90", "Ancient stronghold", 10000000, 48),
    ("keep", "🗼 Keep", "#98FB98", "Tower of power", 12000000, 50),

    # Tier 3: Magical Houses (41-60) - Late mid game, 15M-200M range
    ("wizard_tower", "🧙 Wizard Tower", "#00FF7F", "Mystical spire", 15000000, 55),
    ("enchanted_cottage", "✨ Enchanted Cottage", "#00FA9A", "Fairy tale home", 18000000, 60),
    ("crystal_palace", "💎 Crystal Palace", "#ADFF2F", "Gemstone mansion", 22000000, 65),
    ("floating_castle", "☁️ Floating Castle", "#7FFF00", "Sky-bound fortress", 27000000, 70),
    ("underwater_dome", "🌊 Underwater Dome", "#32CD32", "Aquatic sanctuary", 33000000, 75),
    ("tree_mansion", "🌳 Tree Mansion", "#00FF00", "Living wood palace", 40000000, 80),
    ("ice_palace", "❄️ Ice Palace", "#7CFC00", "Frozen wonderland", 48000000, 85),
    ("fire_temple", "🔥 Fire Temple", "#ADFF2F", "Blazing sanctuary", 58000000, 90),
    ("wind_spire", "💨 Wind Spire", "#9ACD32", "Aerial tower", 70000000, 95),
    ("earth_dome", "🌍 Earth Dome", "#8FBC8F", "Geological marvel", 85000000, 100),
    ("shadow_keep", "🌑 Shadow Keep", "#90EE90", "Dark fortress", 100000000, 105),
    ("light_cathedral", "☀️ Light Cathedral", "#98FB98", "Radiant temple", 120000000, 110),
    ("time_tower", "⏰ Time Tower", "#00FF7F", "Temporal spire", 145000000, 115),
    ("space_station", "🚀 Space Station", "#00FA9A", "Orbital habitat", 175000000, 120),
    ("dimension_gate", "🌀 Dimension Gate", "#ADFF2F", "Portal nexus", 210000000, 125),
    ("void_citadel", "🕳️ Void Citadel", "#7FFF00", "Emptiness fortress", 250000000, 130),
    ("dream_palace", "💭 Dream Palace", "#32CD32", "Subconscious realm", 300000000, 135),
    ("nightmare_tower", "👹 Nightmare Tower", "#00FF00", "Fear incarnate", 360000000, 140),
    ("soul_sanctuary", "👻 Soul Sanctuary", "#7CFC00", "Spirit dwelling", 430000000, 145),
    ("mind_maze", "🧠 Mind Maze", "#ADFF2F", "Psychic labyrinth", 520000000, 150),

    # Tier 4: Cosmic Houses (61-80) - Late game, 600M-50B range
    ("star_forge", "⭐ Star Forge", "#9ACD32", "Stellar workshop", 600000000, 160),
    ("galaxy_hub", "🌌 Galaxy Hub", "#8FBC8F", "Cosmic center", 750000000, 170),
    ("nebula_nest", "🌠 Nebula Nest", "#90EE90", "Stardust home", 950000000, 180),
    ("black_hole_base", "⚫ Black Hole Base", "#98FB98", "Gravity well", 1200000000, 190),
    ("quasar_quarters", "💫 Quasar Quarters", "#00FF7F", "Energy beacon", 1500000000, 200),
    ("pulsar_palace", "🌟 Pulsar Palace", "#00FA9A", "Spinning star home", 1900000000, 210),
    ("supernova_suite", "💥 Supernova Suite", "#ADFF2F", "Explosive dwelling", 2400000000, 220),
    ("wormhole_way", "🕳️ Wormhole Way", "#7FFF00", "Space-time tunnel", 3000000000, 230),
    ("multiverse_manor", "🌐 Multiverse Manor", "#32CD32", "Reality nexus", 3800000000, 240),
    ("infinity_isle", "♾️ Infinity Isle", "#00FF00", "Endless expanse", 4800000000, 250),
    ("eternity_estate", "⏳ Eternity Estate", "#7CFC00", "Timeless realm", 6000000000, 260),
    ("omnipotent_oasis", "🔮 Omnipotent Oasis", "#ADFF2F", "All-powerful refuge", 7500000000, 270),
    ("transcendent_tower", "✨ Transcendent Tower", "#9ACD32", "Beyond reality", 9500000000, 280),
    ("absolute_abode", "⚡ Absolute Abode", "#8FBC8F", "Perfect dwelling", 12000000000, 290),
    ("divine_domain", "👑 Divine Domain", "#90EE90", "Godly residence", 15000000000, 300),
    ("celestial_citadel", "☁️ Celestial Citadel", "#98FB98", "Heavenly fortress", 19000000000, 310),
    ("seraphim_sanctuary", "👼 Seraphim Sanctuary", "#00FF7F", "Angelic haven", 24000000000, 320),
    ("archangel_arcade", "😇 Archangel Arcade", "#00FA9A", "Divine entertainment", 30000000000, 330),
    ("cherub_chamber", "👶 Cherub Chamber", "#ADFF2F", "Innocent dwelling", 38000000000, 340),
    ("throne_room", "👑 Throne Room", "#7FFF00", "Seat of power", 48000000000, 350),

    # Tier 5: Ultimate Houses (81-100) - End game, 60B-10T range
    ("creation_core", "🌟 Creation Core", "#32CD32", "Genesis center", 60000000000, 400),
    ("destruction_dome", "💥 Destruction Dome", "#00FF00", "Apocalypse hub", 80000000000, 450),
    ("balance_bastion", "⚖️ Balance Bastion", "#7CFC00", "Equilibrium fortress", 100000000000, 500),
    ("chaos_castle", "🌪️ Chaos Castle", "#ADFF2F", "Disorder palace", 130000000000, 550),
    ("order_observatory", "📐 Order Observatory", "#9ACD32", "Structure spire", 170000000000, 600),
    ("fate_fortress", "🎭 Fate Fortress", "#8FBC8F", "Destiny dwelling", 220000000000, 650),
    ("luck_lodge", "🍀 Luck Lodge", "#90EE90", "Fortune home", 290000000000, 700),
    ("karma_keep", "☯️ Karma Keep", "#98FB98", "Cosmic justice", 380000000000, 750),
    ("dharma_dome", "🕉️ Dharma Dome", "#00FF7F", "Righteous refuge", 500000000000, 800),
    ("nirvana_nest", "🧘 Nirvana Nest", "#00FA9A", "Enlightened abode", 650000000000, 850),
    ("samsara_suite", "🔄 Samsara Suite", "#ADFF2F", "Cycle sanctuary", 850000000000, 900),
    ("moksha_manor", "🕊️ Moksha Manor", "#7FFF00", "Liberation lodge", 1100000000000, 950),
    ("brahman_base", "🕉️ Brahman Base", "#32CD32", "Universal unity", 1400000000000, 1000),
    ("atman_abode", "👁️ Atman Abode", "#00FF00", "Soul essence", 1800000000000, 1100),
    ("consciousness_core", "🧠 Consciousness Core", "#7CFC00", "Awareness center", 2400000000000, 1200),
    ("existence_estate", "🌌 Existence Estate", "#ADFF2F", "Being itself", 3100000000000, 1300),
    ("reality_realm", "🌍 Reality Realm", "#9ACD32", "Truth domain", 4000000000000, 1400),
    ("truth_tower", "💡 Truth Tower", "#8FBC8F", "Absolute knowledge", 5200000000000, 1500),
    ("wisdom_way", "📚 Wisdom Way", "#90EE90", "Sage sanctuary", 6800000000000, 1600),
    ("omniscience_oasis", "🔮 Omniscience Oasis", "#98FB98", "All-knowing abode", 8800000000000, 1700)
]

# Initialize houses dictionary
for house_id, name, color, description, base_cost, base_power in house_configs_static:
    houses[house_id] = {
        'name': name,
        'color': color,
        'description': description,
        'level': 0,
        'base_cost': base_cost,
        'base_power': base_power,
        'cost': base_cost,
        'power': 0  # Current power (0 when level 0)
    }

# Generate level achievements for each upgrade (now that achievement_configs is defined)
for upgrade_id, upgrade_name, color, description in achievement_configs_static:
    upgrade_display_name = upgrade_name.split(' ', 1)[1] if ' ' in upgrade_name else upgrade_name
    for level in level_milestones:
        achievement_id = f"{upgrade_id}_level_{level}"
        if level == 10:
            name = f"🥉 {upgrade_display_name} Novice"
            desc = f"Reached level {level} with {upgrade_display_name}"
        elif level == 25:
            name = f"🥈 {upgrade_display_name} Apprentice"
            desc = f"Reached level {level} with {upgrade_display_name}"
        elif level == 50:
            name = f"🥇 {upgrade_display_name} Expert"
            desc = f"Reached level {level} with {upgrade_display_name}"
        elif level == 100:
            name = f"💎 {upgrade_display_name} Master"
            desc = f"Reached level {level} with {upgrade_display_name}"
        elif level == 250:
            name = f"👑 {upgrade_display_name} Grandmaster"
            desc = f"Reached level {level} with {upgrade_display_name}"
        elif level == 500:
            name = f"⭐ {upgrade_display_name} Legend"
            desc = f"Reached level {level} with {upgrade_display_name}"
        elif level == 1000:
            name = f"🌟 {upgrade_display_name} Mythic"
            desc = f"Reached level {level} with {upgrade_display_name}"
        elif level == 2500:
            name = f"✨ {upgrade_display_name} Transcendent"
            desc = f"Reached level {level} with {upgrade_display_name}"
        elif level == 5000:
            name = f"🔮 {upgrade_display_name} Omnipotent"
            desc = f"Reached level {level} with {upgrade_display_name}"
        else:  # 10000
            name = f"♾️ {upgrade_display_name} Infinite"
            desc = f"Reached level {level} with {upgrade_display_name}"

        level_achievement_configs.append((achievement_id, name, desc, upgrade_id, level, upgrade_name))

# Generate level achievements for each house (now that house_configs is defined)
for house_id, house_name, house_color, house_description, base_cost, base_power in house_configs_static:
    house_display_name = house_name.split(' ', 1)[1] if ' ' in house_name else house_name
    for level in house_level_milestones:
        achievement_id = f"{house_id}_level_{level}"
        if level == 5:
            name = f"🏠 {house_display_name} Resident"
            desc = f"Upgraded {house_display_name} to level {level}"
        elif level == 10:
            name = f"🏡 {house_display_name} Homeowner"
            desc = f"Upgraded {house_display_name} to level {level}"
        elif level == 25:
            name = f"🏘️ {house_display_name} Investor"
            desc = f"Upgraded {house_display_name} to level {level}"
        elif level == 50:
            name = f"🏰 {house_display_name} Magnate"
            desc = f"Upgraded {house_display_name} to level {level}"
        elif level == 100:
            name = f"👑 {house_display_name} Tycoon"
            desc = f"Upgraded {house_display_name} to level {level}"
        elif level == 250:
            name = f"💎 {house_display_name} Empire"
            desc = f"Upgraded {house_display_name} to level {level}"
        elif level == 500:
            name = f"⭐ {house_display_name} Dynasty"
            desc = f"Upgraded {house_display_name} to level {level}"
        else:  # 1000
            name = f"♾️ {house_display_name} Eternal"
            desc = f"Upgraded {house_display_name} to level {level}"

        house_level_achievement_configs.append((achievement_id, name, desc, house_id, level, house_name))

# Initialize level achievements dictionaries
for achievement_id, name, description, upgrade_id, level, upgrade_name in level_achievement_configs:
    level_achievements[achievement_id] = {
        'name': name,
        'description': description,
        'upgrade_id': upgrade_id,
        'level': level,
        'upgrade_name': upgrade_name,
        'unlocked': False,
        'unlock_time': None
    }

for achievement_id, name, description, house_id, level, house_name in house_level_achievement_configs:
    house_level_achievements[achievement_id] = {
        'name': name,
        'description': description,
        'house_id': house_id,
        'level': level,
        'house_name': house_name,
        'unlocked': False,
        'unlock_time': None
    }

# Auto clicker configurations
def get_auto_clicker_configs():
    """Get auto clicker configurations with current language translations"""
    return [
        ("basic_clicker", get_text("basic_clicker"), get_text("desc_basic_clicker"), 50000, 1.0, "🤖"),
        ("fast_clicker", get_text("fast_clicker"), get_text("desc_fast_clicker"), 150000, 0.5, "⚡"),
        ("turbo_clicker", get_text("turbo_clicker"), get_text("desc_turbo_clicker"), 500000, 0.2, "🚀"),
        ("mega_clicker", get_text("mega_clicker"), get_text("desc_mega_clicker"), 1500000, 0.1, "💥"),
        ("ultra_clicker", get_text("ultra_clicker"), get_text("desc_ultra_clicker"), 5000000, 0.05, "⭐"),
        ("quantum_clicker", get_text("quantum_clicker"), get_text("desc_quantum_clicker"), 15000000, 0.02, "🌌"),
        ("cosmic_clicker", get_text("cosmic_clicker"), get_text("desc_cosmic_clicker"), 50000000, 0.01, "🌠"),
        ("divine_clicker", get_text("divine_clicker"), get_text("desc_divine_clicker"), 150000000, 0.005, "✨"),
        ("infinite_clicker", get_text("infinity_auto_clicker"), get_text("desc_infinite_clicker"), 500000000, 0.002, "♾️"),
        ("omnipotent_clicker", get_text("omnipotent_auto_clicker"), get_text("desc_omnipotent_clicker"), 1000000000, 0.001, "🔮")
    ]

# Static config for initialization (without translations)
auto_clicker_configs_static = [
    ("basic_clicker", "Basic Auto Clicker", "Clicks 1 time per second", 50000, 1.0, "🤖"),
    ("fast_clicker", "Fast Auto Clicker", "Clicks 2 times per second", 150000, 0.5, "⚡"),
    ("turbo_clicker", "Turbo Auto Clicker", "Clicks 5 times per second", 500000, 0.2, "🚀"),
    ("mega_clicker", "Mega Auto Clicker", "Clicks 10 times per second", 1500000, 0.1, "💥"),
    ("ultra_clicker", "Ultra Auto Clicker", "Clicks 20 times per second", 5000000, 0.05, "⭐"),
    ("quantum_clicker", "Quantum Auto Clicker", "Clicks 50 times per second", 15000000, 0.02, "🌌"),
    ("cosmic_clicker", "Cosmic Auto Clicker", "Clicks 100 times per second", 50000000, 0.01, "🌠"),
    ("divine_clicker", "Divine Auto Clicker", "Clicks 200 times per second", 150000000, 0.005, "✨"),
    ("infinite_clicker", "Infinite Auto Clicker", "Clicks 500 times per second", 500000000, 0.002, "♾️"),
    ("omnipotent_clicker", "Omnipotent Auto Clicker", "Clicks 1000 times per second", 1000000000, 0.001, "🔮")
]

# Initialize auto clickers dictionary
for clicker_id, name, description, price, interval, icon in auto_clicker_configs_static:
    auto_clickers[clicker_id] = {
        'name': name,
        'description': description,
        'price': price,
        'interval': interval,  # Time between clicks in seconds
        'icon': icon,
        'owned': False,
        'active': False
    }

# UI references
game_frame = None
power_label = None
total_clicks_label = None
currency_label = None
main_frame = None
main_container = None
coin_button = None
coin_frame = None
minigame_button = None
minigame2_button = None
minigame3_button = None

menu_button = None
menu_frame = None
menu_open = False

upgrade_buttons = {}

# Upgrade system (unchanged)
upgrades = {
    'more_clicks': {'level': 0, 'cost': 50, 'power': 1},
    'lucky_fingers': {'level': 0, 'cost': 200, 'power': 2},
    'golden_touch': {'level': 0, 'cost': 1000, 'power': 5},
    'diamond_hands': {'level': 0, 'cost': 5000, 'power': 10},
    'cosmic_power': {'level': 0, 'cost': 25000, 'power': 25},
    'infinity_clicker': {'level': 0, 'cost': 100000, 'power': 50},
    'turbo_fingers': {'level': 0, 'cost': 250000, 'power': 100},
    'lightning_reflexes': {'level': 0, 'cost': 500000, 'power': 175},
    'cyber_enhancement': {'level': 0, 'cost': 1000000, 'power': 300},
    'quantum_clicking': {'level': 0, 'cost': 2500000, 'power': 500},
    'neural_interface': {'level': 0, 'cost': 5000000, 'power': 750},
    'bionic_arms': {'level': 0, 'cost': 10000000, 'power': 1200},
    'time_manipulation': {'level': 0, 'cost': 25000000, 'power': 2000},
    'reality_bender': {'level': 0, 'cost': 50000000, 'power': 3500},
    'dimension_walker': {'level': 0, 'cost': 100000000, 'power': 6000},
    'multiverse_tapper': {'level': 0, 'cost': 250000000, 'power': 10000},
    'god_mode': {'level': 0, 'cost': 500000000, 'power': 17500},
    'universe_creator': {'level': 0, 'cost': 1000000000, 'power': 30000},
    'omnipotent_clicker': {'level': 0, 'cost': 2500000000, 'power': 50000},
    'transcendent_being': {'level': 0, 'cost': 5000000000, 'power': 85000},
    'abstract_entity': {'level': 0, 'cost': 10000000000, 'power': 150000},
    'concept_manipulator': {'level': 0, 'cost': 25000000000, 'power': 250000},
    'logic_defier': {'level': 0, 'cost': 50000000000, 'power': 425000},
    'mathematics_breaker': {'level': 0, 'cost': 100000000000, 'power': 750000},
    'infinity_surpasser': {'level': 0, 'cost': 250000000000, 'power': 1250000},
    'beyond_comprehension': {'level': 0, 'cost': 500000000000, 'power': 2100000},
    'absolute_clicking': {'level': 0, 'cost': 1000000000000, 'power': 3500000},
    'paradox_wielder': {'level': 0, 'cost': 2500000000000, 'power': 6000000},
    'singularity_master': {'level': 0, 'cost': 5000000000000, 'power': 10000000},
    'existence_controller': {'level': 0, 'cost': 10000000000000, 'power': 17500000},
    'final_evolution': {'level': 0, 'cost': 25000000000000, 'power': 30000000}
}

def save_game():
    game_data = {
        'currency': currency,
        'click_power': click_power,
        'total_clicks': total_clicks,
        'upgrades': upgrades,
        'minigame_unlocked': minigame_unlocked,
        'minigame_cooldown_until': minigame_cooldown_until,
        'minigame2_unlocked': minigame2_unlocked,
        'minigame2_cooldown_until': minigame2_cooldown_until,
        'minigame3_unlocked': minigame3_unlocked,
        'minigame3_cooldown_until': minigame3_cooldown_until,
        'houses': houses,
        'house_bonus_power': house_bonus_power,
        'achievements': achievements,
        'house_achievements': house_achievements,
        'level_achievements': level_achievements,
        'house_level_achievements': house_level_achievements,
        'auto_clickers': auto_clickers,
        'multiplier_bonuses': multiplier_bonuses,
        'current_language': current_language
    }
    try:
        with open('clicker_save.json', 'w') as f:
            json.dump(game_data, f)
    except Exception as e:
        print(f"Error saving game: {e}")

def load_game():
    global currency, click_power, total_clicks, upgrades, minigame_unlocked, minigame_cooldown_until, minigame2_unlocked, minigame2_cooldown_until, minigame3_unlocked, minigame3_cooldown_until, houses, house_bonus_power, achievements, house_achievements, level_achievements, house_level_achievements, auto_clickers, multiplier_bonuses, total_multiplier_bonus, current_language
    try:
        if os.path.exists('clicker_save.json'):
            with open('clicker_save.json', 'r') as f:
                game_data = json.load(f)
            currency = game_data.get('currency', 0)
            click_power = game_data.get('click_power', 1)
            total_clicks = game_data.get('total_clicks', 0)
            minigame_unlocked = game_data.get('minigame_unlocked', False)
            minigame_cooldown_until = game_data.get('minigame_cooldown_until', 0)
            minigame2_unlocked = game_data.get('minigame2_unlocked', False)
            minigame2_cooldown_until = game_data.get('minigame2_cooldown_until', 0)
            minigame3_unlocked = game_data.get('minigame3_unlocked', False)
            minigame3_cooldown_until = game_data.get('minigame3_cooldown_until', 0)

            # Load houses data
            saved_houses = game_data.get('houses', {})
            for house_id in houses:
                if house_id in saved_houses:
                    houses[house_id].update(saved_houses[house_id])
                    # Recalculate cost for NEXT level and power for current level
                    level = houses[house_id]['level']
                    if level > 0:
                        # Calculate cost for next level (current + 1)
                        next_level = level + 1
                        if next_level <= 5:
                            multiplier = 1.2
                        elif next_level <= 15:
                            multiplier = 1.3
                        elif next_level <= 30:
                            multiplier = 1.4
                        else:
                            multiplier = 1.5
                        houses[house_id]['cost'] = int(houses[house_id]['base_cost'] * (multiplier ** next_level))
                        houses[house_id]['power'] = houses[house_id]['base_power'] * level

            house_bonus_power = game_data.get('house_bonus_power', 0)
            calculate_house_bonus()  # Recalculate in case of data inconsistency

            # Load achievements data
            saved_achievements = game_data.get('achievements', {})
            for achievement_id in achievements:
                if achievement_id in saved_achievements:
                    achievements[achievement_id].update(saved_achievements[achievement_id])

            # Load house achievements data
            saved_house_achievements = game_data.get('house_achievements', {})
            for house_achievement_id in house_achievements:
                if house_achievement_id in saved_house_achievements:
                    house_achievements[house_achievement_id].update(saved_house_achievements[house_achievement_id])

            # Load level achievements data
            saved_level_achievements = game_data.get('level_achievements', {})
            for level_achievement_id in level_achievements:
                if level_achievement_id in saved_level_achievements:
                    level_achievements[level_achievement_id].update(saved_level_achievements[level_achievement_id])

            # Load house level achievements data
            saved_house_level_achievements = game_data.get('house_level_achievements', {})
            for house_level_achievement_id in house_level_achievements:
                if house_level_achievement_id in saved_house_level_achievements:
                    house_level_achievements[house_level_achievement_id].update(saved_house_level_achievements[house_level_achievement_id])

            # Load auto clickers data
            saved_auto_clickers = game_data.get('auto_clickers', {})
            for clicker_id in auto_clickers:
                if clicker_id in saved_auto_clickers:
                    auto_clickers[clicker_id].update(saved_auto_clickers[clicker_id])

            # Load multiplier bonuses data
            saved_multipliers = game_data.get('multiplier_bonuses', {})
            for multiplier_id in multiplier_bonuses:
                if multiplier_id in saved_multipliers:
                    multiplier_bonuses[multiplier_id].update(saved_multipliers[multiplier_id])

            # Recalculate total multiplier bonus
            calculate_total_multiplier()

            # Load language preference
            if 'current_language' in game_data:
                saved_language = game_data['current_language']
                # Only use saved language if it's valid
                if saved_language in translations:
                    current_language = saved_language
                else:
                    current_language = "en"  # Default to English if invalid

            # Start auto clicker system if any are owned and active
            has_active_clickers = any(clicker['owned'] and clicker['active'] for clicker in auto_clickers.values())
            if has_active_clickers:
                start_auto_clicker_system()
            saved_upgrades = game_data.get('upgrades', {})
            for upgrade_id in upgrades:
                if upgrade_id in saved_upgrades:
                    upgrades[upgrade_id].update(saved_upgrades[upgrade_id])
    except Exception as e:
        print(f"Error loading game: {e}")

def toggle_menu():
    global menu_open
    if menu_open:
        menu_frame.place_forget()
        menu_button.config(text="☰", bg="#3498db")
        menu_open = False
    else:
        menu_frame.place(x=10, y=70, width=200, height=350)
        menu_button.config(text="✕", bg="#e74c3c")
        menu_open = True

def emergency_exit():
    save_game()
    root.destroy()

def create_menu_button(parent):
    global menu_button, menu_frame
    menu_button = tk.Button(
        parent,
        text="☰",
        font=("Segoe UI", 20, "bold"),
        bg="#3498db",
        fg="white",
        activebackground="#2980b9",
        activeforeground="white",
        width=3,
        height=1,
        command=toggle_menu,
        cursor="hand2",
        relief="flat",
        bd=2
    )
    menu_button.place(x=10, y=10)
    menu_frame = tk.Frame(
        parent,
        bg="#34495e",
        relief="raised",
        bd=2
    )
    menu_title = tk.Label(
        menu_frame,
        text="🎮 MENU",
        font=("Segoe UI", 16, "bold"),
        bg="#34495e",
        fg="white"
    )
    menu_title.pack(pady=10)
    menu_buttons = [
        ("📊 Statistics", lambda: show_stats_menu()),
        ("⚙️ Settings", lambda: show_settings_menu()),
        ("💾 Save Game", lambda: [save_game(), toggle_menu()]),
        ("🔄 Reset Game", lambda: reset_game_confirm()),
        ("❌ Close", toggle_menu),
    ]
    for text, command in menu_buttons:
        btn = tk.Button(
            menu_frame,
            text=text,
            font=("Segoe UI", 12),
            bg="#2c3e50",
            fg="white",
            activebackground="#3498db",
            activeforeground="white",
            width=18,
            command=command,
            cursor="hand2",
            relief="flat",
            bd=1
        )
        btn.pack(pady=5, padx=10, fill="x")
    emergency_btn = tk.Button(
        menu_frame,
        text="🛑 EMERGENCY EXIT",
        font=("Segoe UI", 12, "bold"),
        bg="#e74c3c",
        fg="white",
        activebackground="#c0392b",
        activeforeground="white",
        width=18,
        command=emergency_exit,
        cursor="X_cursor",
        relief="raised",
        bd=2
    )
    emergency_btn.pack(pady=(30, 10), padx=10, fill="x")

def show_stats_menu():
    stats_text = f"""
📊 GAME STATISTICS

💰 Total Coins: {currency:,}
⚡ Click Power: {click_power:,}
🖱️ Total Clicks: {total_clicks:,}
🔥 Coins per Click: {click_power:,}

🛒 UPGRADE LEVELS:
"""
    owned_upgrades = [(name, data['level']) for name, data in upgrades.items() if data['level'] > 0]
    owned_upgrades.sort(key=lambda x: x[1], reverse=True)
    for name, level in owned_upgrades[:5]:
        formatted_name = name.replace('_', ' ').title()
        stats_text += f"• {formatted_name}: Level {level}\n"
    stats_window = tk.Toplevel(root)
    stats_window.title("Game Statistics")
    stats_window.geometry("400x500")
    stats_window.configure(bg="#2c3e50")
    stats_window.resizable(False, False)
    stats_window.transient(root)
    stats_window.grab_set()
    stats_label = tk.Label(
        stats_window,
        text=stats_text,
        font=("Consolas", 12),
        bg="#2c3e50",
        fg="white",
        justify="left",
        anchor="nw"
    )
    stats_label.pack(padx=20, pady=20, fill="both", expand=True)
    close_btn = tk.Button(
        stats_window,
        text="Close",
        font=("Segoe UI", 12, "bold"),
        bg="#e74c3c",
        fg="white",
        command=stats_window.destroy,
        cursor="hand2"
    )
    close_btn.pack(pady=10)
    toggle_menu()

def show_settings_menu():
    settings_window = tk.Toplevel(root)
    settings_window.title("Settings")
    settings_window.geometry("300x200")
    settings_window.configure(bg="#2c3e50")
    settings_window.resizable(False, False)
    settings_window.transient(root)
    settings_window.grab_set()
    title_label = tk.Label(
        settings_window,
        text="⚙️ SETTINGS",
        font=("Segoe UI", 16, "bold"),
        bg="#2c3e50",
        fg="white"
    )
    title_label.pack(pady=20)
    fullscreen_btn = tk.Button(
        settings_window,
        text="Toggle Fullscreen",
        font=("Segoe UI", 12),
        bg="#3498db",
        fg="white",
        command=lambda: [root.attributes('-fullscreen', not root.attributes('-fullscreen')), settings_window.destroy()],
        cursor="hand2",
        width=20
    )
    fullscreen_btn.pack(pady=10)
    close_btn = tk.Button(
        settings_window,
        text="Close",
        font=("Segoe UI", 12, "bold"),
        bg="#e74c3c",
        fg="white",
        command=settings_window.destroy,
        cursor="hand2",
        width=20
    )
    close_btn.pack(pady=10)
    toggle_menu()

def reset_game_confirm():
    import tkinter.messagebox as msgbox
    if msgbox.askyesno("Reset Game", "Are you sure you want to reset all progress?\n\nThis cannot be undone!"):
        global currency, click_power, total_clicks, upgrades, minigame_unlocked, minigame_cooldown_until, minigame2_unlocked, minigame2_cooldown_until, minigame3_unlocked, minigame3_cooldown_until, houses, house_bonus_power, achievements, house_achievements, level_achievements, house_level_achievements
        currency = 0
        click_power = 1
        total_clicks = 0
        minigame_unlocked = False
        minigame_cooldown_until = 0
        minigame2_unlocked = False
        minigame2_cooldown_until = 0
        minigame3_unlocked = False
        minigame3_cooldown_until = 0
        house_bonus_power = 0

        # Reset all houses to level 0
        for house_id, name, color, description, base_cost, base_power in house_configs_static:
            houses[house_id] = {
                'name': name,
                'color': color,
                'description': description,
                'level': 0,
                'base_cost': base_cost,
                'base_power': base_power,
                'cost': base_cost,
                'power': 0
            }

        # Reset all achievements
        for upgrade_id, name, description, upgrade_name in achievement_configs_static:
            achievements[upgrade_id] = {
                'name': name,
                'description': description,
                'upgrade_name': upgrade_name,
                'unlocked': False,
                'unlock_time': None
            }

        # Reset all house achievements
        for house_id, name, description, house_name in house_achievement_configs:
            house_achievements[house_id] = {
                'name': name,
                'description': description,
                'house_name': house_name,
                'unlocked': False,
                'unlock_time': None
            }

        # Reset all level achievements
        for achievement_id, name, description, upgrade_id, level, upgrade_name in level_achievement_configs:
            level_achievements[achievement_id] = {
                'name': name,
                'description': description,
                'upgrade_id': upgrade_id,
                'level': level,
                'upgrade_name': upgrade_name,
                'unlocked': False,
                'unlock_time': None
            }

        # Reset all house level achievements
        for achievement_id, name, description, house_id, level, house_name in house_level_achievement_configs:
            house_level_achievements[achievement_id] = {
                'name': name,
                'description': description,
                'house_id': house_id,
                'level': level,
                'house_name': house_name,
                'unlocked': False,
                'unlock_time': None
            }
        original_costs = {
            'more_clicks': 50, 'lucky_fingers': 200, 'golden_touch': 1000,
            'diamond_hands': 5000, 'cosmic_power': 25000, 'infinity_clicker': 100000,
            'turbo_fingers': 250000, 'lightning_reflexes': 500000, 'cyber_enhancement': 1000000,
            'quantum_clicking': 2500000, 'neural_interface': 5000000, 'bionic_arms': 10000000,
            'time_manipulation': 25000000, 'reality_bender': 50000000, 'dimension_walker': 100000000,
            'multiverse_tapper': 250000000, 'god_mode': 500000000, 'universe_creator': 1000000000,
            'omnipotent_clicker': 2500000000, 'transcendent_being': 5000000000, 'abstract_entity': 10000000000,
            'concept_manipulator': 25000000000, 'logic_defier': 50000000000, 'mathematics_breaker': 100000000000,
            'infinity_surpasser': 250000000000, 'beyond_comprehension': 500000000000, 'absolute_clicking': 1000000000000,
            'paradox_wielder': 2500000000000, 'singularity_master': 5000000000000, 'existence_controller': 10000000000000,
            'final_evolution': 25000000000000
        }
        for upgrade_id in upgrades:
            upgrades[upgrade_id]['level'] = 0
            if upgrade_id in original_costs:
                upgrades[upgrade_id]['cost'] = original_costs[upgrade_id]
        update_all_displays()
        save_game()
        msgbox.showinfo("Game Reset", "Game has been reset successfully!")
    toggle_menu()

def buy_upgrade(upgrade_id):
    global currency, click_power, minigame_unlocked, minigame2_unlocked, minigame3_unlocked
    upgrade_data = upgrades[upgrade_id]
    if currency >= upgrade_data['cost']:
        # Check if this is the first time buying this upgrade (for achievement)
        is_first_purchase = upgrade_data['level'] == 0

        currency -= upgrade_data['cost']
        click_power += upgrade_data['power']
        upgrade_data['level'] += 1
        upgrade_data['cost'] = int(upgrade_data['cost'] * 2.2)

        # Unlock achievement for first-time purchase
        if is_first_purchase:
            unlock_achievement(upgrade_id)

        # Check for level achievements
        check_level_achievements(upgrade_id, upgrade_data['level'])

        # Unlock minigame if quantum_clicking is bought for the first time
        if not minigame_unlocked and upgrade_id == "quantum_clicking" and upgrade_data['level'] == 1:
            minigame_unlocked = True
            show_minigame_unlocked_message("🎮 Minigame Unlocked!\nCheck out the new challenge!")
        # Unlock minigame 2 if transcendent_being is bought for the first time
        if not minigame2_unlocked and upgrade_id == "transcendent_being" and upgrade_data['level'] == 1:
            minigame2_unlocked = True
            show_minigame_unlocked_message("🎯 Speed Challenge Unlocked!\nTest your rapid clicking skills!")
        # Unlock minigame 3 if final_evolution is bought for the first time
        if not minigame3_unlocked and upgrade_id == "final_evolution" and upgrade_data['level'] == 1:
            minigame3_unlocked = True
            show_minigame_unlocked_message("⚡ Godly Clicker Unlocked!\nThe final test of clicking mastery!")
        update_all_displays()
        save_game()
        show_upgrade_success_beside_button(upgrade_id)
    else:
        show_insufficient_funds_beside_button(upgrade_id)

def create_main_interface():
    global game_frame, currency_label, coin_button, power_label, total_clicks_label, main_frame, main_container, coin_frame

    print("Debug: Creating main interface...")

    game_frame = tk.Frame(root, bg="#1a1a2e")
    game_frame.pack(fill="both", expand=True)
    main_container = tk.Frame(game_frame, bg="#1a1a2e")
    main_container.pack(fill="both", expand=True)
    game_area = tk.Frame(main_container, bg="#1a1a2e")
    game_area.pack(side="left", fill="both", expand=True)
    header_frame = tk.Frame(game_area, bg="#16213e", height=120)
    header_frame.pack(fill="x", pady=(0, 20))
    header_frame.pack_propagate(False)
    currency_label = tk.Label(
        header_frame, text=f"💰 {currency:,} Coins",
        font=("Segoe UI", 28, "bold"), bg="#16213e", fg="#f39c12"
    )
    currency_label.pack(pady=(15, 5))
    power_label = tk.Label(
        header_frame, text=f"⚡ Power: {click_power} per click",
        font=("Segoe UI", 16), bg="#16213e", fg="#3498db"
    )
    power_label.pack(pady=2)
    total_clicks_label = tk.Label(
        header_frame, text=f"🖱️ Total Clicks: {total_clicks:,}",
        font=("Segoe UI", 14), bg="#16213e", fg="#2ecc71"
    )
    total_clicks_label.pack(pady=2)
    main_frame = tk.Frame(game_area, bg="#1a1a2e")
    main_frame.pack(fill="both", expand=True)
    coin_frame = tk.Frame(main_frame, bg="#1a1a2e")
    coin_frame.place(relx=0.5, rely=0.5, anchor="center")
    if coin_photo:
        coin_btn = tk.Button(
            coin_frame,
            image=coin_photo,
            bg="#1a1a2e",
            activebackground="#1a1a2e",
            command=click_item_with_effects,
            borderwidth=0,
            highlightthickness=0,
            relief="flat",
            cursor="hand2"
        )
        coin_btn.image = coin_photo
        coin_btn.pack()
        globals()['coin_button'] = coin_btn
    else:
        coin_btn = tk.Button(
            coin_frame,
            text="🪙",
            font=("Arial", 100),
            bg="#1a1a2e",
            activebackground="#1a1a2e",
            fg="#f39c12",
            command=click_item_with_effects,
            borderwidth=0,
            highlightthickness=0,
            relief="flat",
            cursor="hand2"
        )
        coin_btn.pack()
        globals()['coin_button'] = coin_btn
    # Upgrade panel
    upgrade_frame = tk.Frame(main_container, bg="#0f3460", width=380)
    upgrade_frame.pack(side="right", fill="y")
    upgrade_frame.pack_propagate(False)
    upgrade_header = tk.Frame(upgrade_frame, bg="#0f3460")
    upgrade_header.pack(fill="x", pady=(20, 10))
    upgrade_label = tk.Label(
        upgrade_header, text="🛒 UPGRADES", font=("Segoe UI", 24, "bold"),
        bg="#0f3460", fg="#ecf0f1"
    )
    upgrade_label.pack()
    scroll_container = tk.Frame(upgrade_frame, bg="#0f3460")
    scroll_container.pack(fill="both", expand=True, padx=10, pady=(0, 20))
    canvas = tk.Canvas(scroll_container, bg="#0f3460", highlightthickness=0)
    scrollbar = tk.Scrollbar(scroll_container, orient="vertical", command=canvas.yview,
                             bg="#16213e", troughcolor="#0f3460", activebackground="#2c3e50")
    scrollable_frame = tk.Frame(canvas, bg="#0f3460")
    def configure_scroll_region(event=None):
        canvas.configure(scrollregion=canvas.bbox("all"))
    scrollable_frame.bind("<Configure>", configure_scroll_region)
    canvas_window = canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
    def configure_canvas_width(event=None):
        canvas_width = canvas.winfo_width()
        canvas.itemconfig(canvas_window, width=canvas_width)
    canvas.bind("<Configure>", configure_canvas_width)
    canvas.configure(yscrollcommand=scrollbar.set)
    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")
    _bind_to_mousewheel(canvas)
    upgrade_configs = [
        ("more_clicks", get_text("more_clicks"), "#9b59b6", get_text("desc_more_clicks")),
        ("lucky_fingers", get_text("lucky_fingers"), "#e67e22", get_text("desc_lucky_fingers")),
        ("golden_touch", get_text("golden_touch"), "#f1c40f", get_text("desc_golden_touch")),
        ("diamond_hands", get_text("diamond_hands"), "#3498db", get_text("desc_diamond_hands")),
        ("cosmic_power", get_text("cosmic_power"), "#8e44ad", get_text("desc_cosmic_power")),
        ("infinity_clicker", get_text("infinity_clicker"), "#e74c3c", get_text("desc_infinity_clicker")),
        ("turbo_fingers", get_text("turbo_fingers"), "#ff6b6b", get_text("desc_turbo_fingers")),
        ("lightning_reflexes", get_text("lightning_reflexes"), "#4ecdc4", get_text("desc_lightning_reflexes")),
        ("cyber_enhancement", get_text("cyber_enhancement"), "#45b7d1", get_text("desc_cyber_enhancement")),
        ("quantum_clicking", get_text("quantum_clicking"), "#96ceb4", get_text("desc_quantum_clicking")),
        ("neural_interface", get_text("neural_interface"), "#ffeaa7", get_text("desc_neural_interface")),
        ("bionic_arms", get_text("bionic_arms"), "#dda0dd", get_text("desc_bionic_arms")),
        ("time_manipulation", get_text("time_manipulation"), "#98d8c8", get_text("desc_time_manipulation")),
        ("reality_bender", get_text("reality_bender"), "#f7dc6f", get_text("desc_reality_bender")),
        ("dimension_walker", get_text("dimension_walker"), "#bb8fce", get_text("desc_dimension_walker")),
        ("multiverse_tapper", get_text("multiverse_tapper"), "#85c1e9", get_text("desc_multiverse_tapper")),
        ("god_mode", get_text("god_mode"), "#f8c471", get_text("desc_god_mode")),
        ("universe_creator", get_text("universe_creator"), "#f1948a", get_text("desc_universe_creator")),
        ("omnipotent_clicker", get_text("omnipotent_clicker"), "#c39bd3", get_text("desc_omnipotent_clicker")),
        ("transcendent_being", get_text("transcendent_being"), "#7fb3d3", get_text("desc_transcendent_being")),
        ("abstract_entity", get_text("abstract_entity"), "#abebc6", get_text("desc_abstract_entity")),
        ("concept_manipulator", get_text("concept_manipulator"), "#f9e79f", get_text("desc_concept_manipulator")),
        ("logic_defier", get_text("logic_defier"), "#f5b7b1", get_text("desc_logic_defier")),
        ("mathematics_breaker", get_text("mathematics_breaker"), "#d7bde2", get_text("desc_mathematics_breaker")),
        ("infinity_surpasser", get_text("infinity_surpasser"), "#a9cce3", get_text("desc_infinity_surpasser")),
        ("beyond_comprehension", get_text("beyond_comprehension"), "#a3e4d7", get_text("desc_beyond_comprehension")),
        ("absolute_clicking", get_text("absolute_clicking"), "#fad7a0", get_text("desc_absolute_clicking")),
        ("paradox_wielder", get_text("paradox_wielder"), "#edbb99", get_text("desc_paradox_wielder")),
        ("singularity_master", get_text("singularity_master"), "#d5a6bd", get_text("desc_singularity_master")),
        ("existence_controller", get_text("existence_controller"), "#a6acaf", get_text("desc_existence_controller")),
        ("final_evolution", get_text("final_evolution"), "#ffd700", get_text("desc_final_evolution"))
    ]
    for upgrade_id, name, color, description in upgrade_configs:
        create_upgrade_button(scrollable_frame, upgrade_id, name, color, description)
    root.after(100, configure_scroll_region)
    create_menu_button(root)
    create_house_button_main()
    create_achievements_button_main()
    create_shop_button_main()
    add_minigame_button()

def unlock_achievement(upgrade_id):
    """Unlock an achievement for purchasing an upgrade for the first time"""
    if upgrade_id in achievements and not achievements[upgrade_id]['unlocked']:
        achievements[upgrade_id]['unlocked'] = True
        achievements[upgrade_id]['unlock_time'] = int(time.time())

        # Add to notification queue
        achievement_data = achievements[upgrade_id]
        achievement_notifications.append({
            'name': achievement_data['name'],
            'description': achievement_data['description'],
            'upgrade_name': achievement_data['upgrade_name']
        })

        # Show achievement notification
        show_achievement_notification(achievement_data, "upgrade")
        save_game()

def unlock_house_achievement(house_id):
    """Unlock an achievement for purchasing a house for the first time"""
    if house_id in house_achievements and not house_achievements[house_id]['unlocked']:
        house_achievements[house_id]['unlocked'] = True
        house_achievements[house_id]['unlock_time'] = int(time.time())

        # Add to notification queue
        achievement_data = house_achievements[house_id]
        achievement_notifications.append({
            'name': achievement_data['name'],
            'description': achievement_data['description'],
            'house_name': achievement_data['house_name']
        })

        # Show achievement notification
        show_achievement_notification(achievement_data, "house")
        save_game()

def check_level_achievements(upgrade_id, new_level):
    """Check and unlock level-based achievements for upgrades"""
    for level in level_milestones:
        if new_level >= level:
            achievement_id = f"{upgrade_id}_level_{level}"
            if achievement_id in level_achievements and not level_achievements[achievement_id]['unlocked']:
                level_achievements[achievement_id]['unlocked'] = True
                level_achievements[achievement_id]['unlock_time'] = int(time.time())

                # Show achievement notification
                achievement_data = level_achievements[achievement_id]
                show_achievement_notification(achievement_data, "level")
                save_game()

def check_house_level_achievements(house_id, new_level):
    """Check and unlock level-based achievements for houses"""
    for level in house_level_milestones:
        if new_level >= level:
            achievement_id = f"{house_id}_level_{level}"
            if achievement_id in house_level_achievements and not house_level_achievements[achievement_id]['unlocked']:
                house_level_achievements[achievement_id]['unlocked'] = True
                house_level_achievements[achievement_id]['unlock_time'] = int(time.time())

                # Show achievement notification
                achievement_data = house_level_achievements[achievement_id]
                show_achievement_notification(achievement_data, "house_level")
                save_game()

def start_auto_clicker_system():
    """Start the background auto clicker system"""
    global auto_clicker_running, auto_clicker_thread

    if not auto_clicker_running:
        print("Starting auto clicker system...")  # Debug
        auto_clicker_running = True
        auto_clicker_thread = threading.Thread(target=auto_clicker_worker, daemon=True)
        auto_clicker_thread.start()
        print("Auto clicker thread started!")  # Debug
    else:
        print("Auto clicker system already running")  # Debug

def stop_auto_clicker_system():
    """Stop the background auto clicker system"""
    global auto_clicker_running
    auto_clicker_running = False

def auto_clicker_worker():
    """Background worker that handles all auto clickers"""
    global currency, total_clicks, auto_clicker_running, click_power, house_bonus_power

    print("Auto clicker worker started!")  # Debug

    while auto_clicker_running:
        try:
            current_time = time.time()

            # Check each auto clicker
            for clicker_id, clicker_data in auto_clickers.items():
                if clicker_data['owned'] and clicker_data['active']:
                    # Initialize last_click_time if not exists
                    if 'last_click_time' not in clicker_data:
                        clicker_data['last_click_time'] = current_time
                        print(f"Initialized {clicker_id} last_click_time")  # Debug

                    # Check if enough time has passed for this clicker
                    time_since_last = current_time - clicker_data['last_click_time']
                    if time_since_last >= clicker_data['interval']:
                        # Calculate how many clicks should have happened
                        clicks_to_add = int(time_since_last / clicker_data['interval'])

                        # Perform auto clicks with multiplier bonuses
                        effective_power = get_effective_click_power()
                        currency += effective_power * clicks_to_add
                        total_clicks += clicks_to_add

                        # Update last click time
                        clicker_data['last_click_time'] = current_time

                        print(f"{clicker_id} performed {clicks_to_add} clicks, added {effective_power * clicks_to_add} currency")  # Debug

                        # Update displays on main thread (less frequently to avoid lag)
                        try:
                            root.after_idle(update_all_displays)
                        except:
                            pass  # Window might be closed

            # Sleep for a reasonable time to prevent excessive CPU usage
            time.sleep(0.1)  # 100ms sleep

        except Exception as e:
            print(f"Auto clicker error: {e}")
            time.sleep(1.0)  # Longer sleep on error

    print("Auto clicker worker stopped!")  # Debug

def buy_auto_clicker(clicker_id):
    """Purchase an auto clicker"""
    global currency

    clicker_data = auto_clickers[clicker_id]
    if currency >= clicker_data['price'] and not clicker_data['owned']:
        currency -= clicker_data['price']
        clicker_data['owned'] = True
        clicker_data['active'] = True
        clicker_data['last_click_time'] = time.time()

        print(f"Purchased auto clicker: {clicker_id}")  # Debug

        # Start the auto clicker system if not already running
        start_auto_clicker_system()

        update_all_displays()
        save_game()
        return True
    return False

def toggle_auto_clicker(clicker_id):
    """Toggle an auto clicker on/off"""
    if auto_clickers[clicker_id]['owned']:
        auto_clickers[clicker_id]['active'] = not auto_clickers[clicker_id]['active']
        save_game()
        return True
    return False

def calculate_total_multiplier():
    """Calculate the total multiplier bonus from all purchased multipliers"""
    global total_multiplier_bonus
    total_multiplier_bonus = sum(data['bonus'] for data in multiplier_bonuses.values() if data['purchased'])
    return total_multiplier_bonus

def get_effective_click_power():
    """Get the effective click power including all bonuses"""
    base_power = click_power + house_bonus_power
    multiplier = 1.0 + total_multiplier_bonus
    return int(base_power * multiplier)

def buy_multiplier(multiplier_id):
    """Purchase a multiplier bonus"""
    global currency

    if multiplier_id in multiplier_bonuses:
        multiplier_data = multiplier_bonuses[multiplier_id]
        if currency >= multiplier_data['price'] and not multiplier_data['purchased']:
            currency -= multiplier_data['price']
            multiplier_data['purchased'] = True

            # Recalculate total multiplier
            calculate_total_multiplier()

            print(f"Purchased {multiplier_data['name']}! Total multiplier bonus: +{total_multiplier_bonus*100:.0f}%")
            update_all_displays()
            save_game()
            return True
    return False

def test_auto_clicker_system():
    """Test function to verify auto clicker system"""
    global currency
    print("=== AUTO CLICKER SYSTEM TEST ===")
    print(f"Auto clicker running: {auto_clicker_running}")
    print(f"Thread alive: {auto_clicker_thread.is_alive() if auto_clicker_thread else 'No thread'}")

    for clicker_id, data in auto_clickers.items():
        if data['owned']:
            print(f"{clicker_id}: owned={data['owned']}, active={data['active']}, interval={data['interval']}")

    # Give a small amount of currency for testing
    old_currency = currency
    currency += 1000
    print(f"Added 1000 test currency (was {old_currency}, now {currency})")
    update_all_displays()

    # Try to start the system manually
    start_auto_clicker_system()
    print("=== END TEST ===")

def show_achievement_notification(achievement_data, achievement_type="upgrade"):
    """Show a small achievement notification in the left corner"""
    global current_achievement_popup

    # Remove previous notification if it exists
    if current_achievement_popup and current_achievement_popup.winfo_exists():
        current_achievement_popup.destroy()

    # Determine colors and icons based on achievement type
    if achievement_type == "upgrade":
        bg_color = "#f39c12"
        icon = "🏆"
    elif achievement_type == "house":
        bg_color = "#27ae60"
        icon = "🏠"
    elif achievement_type == "level":
        bg_color = "#9b59b6"
        icon = "⭐"
    else:  # house_level
        bg_color = "#e67e22"
        icon = "🏰"

    # Create small notification frame in bottom-left corner
    notification_frame = tk.Frame(root, bg=bg_color, relief="raised", bd=2)
    # Position at bottom-left: 20px from left, 100px from bottom
    window_height = root.winfo_height()
    y_position = window_height - 100 if window_height > 100 else 20
    notification_frame.place(x=20, y=y_position, width=300, height=80)
    current_achievement_popup = notification_frame

    # Icon and title
    header_frame = tk.Frame(notification_frame, bg=bg_color)
    header_frame.pack(fill="x", padx=8, pady=5)

    icon_label = tk.Label(
        header_frame,
        text=icon,
        font=("Segoe UI", 16),
        bg=bg_color, fg="white"
    )
    icon_label.pack(side="left")

    title_label = tk.Label(
        header_frame,
        text="Achievement Unlocked!",
        font=("Segoe UI", 10, "bold"),
        bg=bg_color, fg="white"
    )
    title_label.pack(side="left", padx=(5, 0))

    # Achievement name (truncated if too long)
    name_text = achievement_data['name']
    if len(name_text) > 35:
        name_text = name_text[:32] + "..."

    name_label = tk.Label(
        notification_frame,
        text=name_text,
        font=("Segoe UI", 9, "bold"),
        bg=bg_color, fg="white",
        wraplength=280
    )
    name_label.pack(padx=8, pady=(0, 5))

    # Slide-in animation
    def slide_in(step=0):
        if step < 10 and notification_frame.winfo_exists():
            # Slide from left edge to final position
            x_pos = -280 + (step * 30)  # Start off-screen, slide to x=20
            notification_frame.place(x=x_pos, y=y_position, width=300, height=80)
            root.after(20, lambda: slide_in(step + 1))
        elif step == 10 and notification_frame.winfo_exists():
            # Final position at bottom-left
            notification_frame.place(x=20, y=y_position, width=300, height=80)
            # Schedule auto-close
            root.after(3000, auto_close)  # Auto-close after 3 seconds

    def auto_close():
        if notification_frame.winfo_exists():
            slide_out()

    def slide_out(step=0):
        if step < 10 and notification_frame.winfo_exists():
            # Slide back to left edge
            x_pos = 20 - (step * 30)
            notification_frame.place(x=x_pos, y=y_position, width=300, height=80)
            root.after(20, lambda: slide_out(step + 1))
        elif notification_frame.winfo_exists():
            notification_frame.destroy()
            if current_achievement_popup == notification_frame:
                current_achievement_popup = None

    # Add click to close functionality
    def close_notification(event=None):
        if notification_frame.winfo_exists():
            slide_out()

    notification_frame.bind("<Button-1>", close_notification)
    header_frame.bind("<Button-1>", close_notification)
    icon_label.bind("<Button-1>", close_notification)
    title_label.bind("<Button-1>", close_notification)
    name_label.bind("<Button-1>", close_notification)

    # Start slide-in animation
    slide_in()

    # Flash the notification briefly to draw attention
    def flash_notification(count=0):
        if count < 3 and notification_frame.winfo_exists():
            # Alternate between normal and slightly brighter color
            flash_color = "#ffffff" if count % 2 == 0 else bg_color
            notification_frame.config(bg=flash_color)
            header_frame.config(bg=flash_color)
            icon_label.config(bg=flash_color)
            title_label.config(bg=flash_color)
            name_label.config(bg=flash_color)
            root.after(100, lambda: flash_notification(count + 1))
        elif notification_frame.winfo_exists():
            # Return to normal color
            notification_frame.config(bg=bg_color)
            header_frame.config(bg=bg_color)
            icon_label.config(bg=bg_color)
            title_label.config(bg=bg_color)
            name_label.config(bg=bg_color)

    # Start flash effect after slide-in completes
    root.after(200, flash_notification)

def calculate_house_bonus():
    global house_bonus_power
    house_bonus_power = 0
    for house_data in houses.values():
        house_bonus_power += house_data['power']

def buy_house(house_id):
    global currency
    house_data = houses[house_id]
    if currency >= house_data['cost']:
        # Check if this is the first time buying this house (for achievement)
        is_first_purchase = house_data['level'] == 0

        currency -= house_data['cost']
        house_data['level'] += 1
        # Calculate new power: base_power * level
        house_data['power'] = house_data['base_power'] * house_data['level']
        # Calculate cost for NEXT level (current level + 1)
        # Use progressive scaling based on the next level we're calculating for
        next_level = house_data['level'] + 1
        if next_level <= 5:
            multiplier = 1.2
        elif next_level <= 15:
            multiplier = 1.3
        elif next_level <= 30:
            multiplier = 1.4
        else:
            multiplier = 1.5

        # Calculate cost for next level: base_cost * (multiplier ^ next_level)
        house_data['cost'] = int(house_data['base_cost'] * (multiplier ** next_level))

        # Unlock house achievement for first-time purchase
        if is_first_purchase:
            unlock_house_achievement(house_id)

        # Check for house level achievements
        check_house_level_achievements(house_id, house_data['level'])

        calculate_house_bonus()
        update_all_displays()
        save_game()
        show_upgrade_success_beside_button(house_id)
        # Update only the specific house button and stats (no full refresh)
        update_single_house_button(house_id)
        update_house_stats_display()
    else:
        show_insufficient_funds_beside_button(house_id)

def update_single_house_button(house_id):
    """Update only the specific house button that was upgraded"""
    if house_id in house_button_widgets and current_interface == "house":
        button_widgets = house_button_widgets[house_id]
        house_data = houses[house_id]
        can_afford = currency >= house_data['cost']

        # Update name label (level changed)
        if 'name_label' in button_widgets:
            button_widgets['name_label'].config(
                text=f"{house_data['name']} (Level {house_data['level']})",
                fg=house_data['color'] if can_afford else "#7f8c8d"
            )

        # Update description label (power changed)
        if 'desc_label' in button_widgets:
            if house_data['level'] > 0:
                power_text = f"Power: +{house_data['power']:,} | Next: +{house_data['base_power']:,}"
            else:
                power_text = f"Power: +{house_data['base_power']:,} per level"

            button_widgets['desc_label'].config(
                text=f"{house_data['description']} | {power_text}",
                fg="#bdc3c7" if can_afford else "#7f8c8d"
            )

        # Update cost label (cost changed)
        if 'cost_label' in button_widgets:
            button_widgets['cost_label'].config(
                text=f"💰 {house_data['cost']:,}",
                fg="#f39c12" if can_afford else "#7f8c8d"
            )

        # Update buy button
        if 'buy_button' in button_widgets:
            button_widgets['buy_button'].config(
                text="Upgrade" if house_data['level'] > 0 else "Buy",
                bg=house_data['color'] if can_afford else "#7f8c8d",
                state="normal" if can_afford else "disabled",
                cursor="hand2" if can_afford else "arrow"
            )

        # Update cost info label
        if 'cost_info_label' in button_widgets:
            if house_data['level'] > 0:
                current_cost = house_data['cost']
                level = house_data['level']
                next_level = level + 1
                if next_level <= 5:
                    multiplier = 1.2
                elif next_level <= 15:
                    multiplier = 1.3
                elif next_level <= 30:
                    multiplier = 1.4
                else:
                    multiplier = 1.5
                next_cost = int(house_data['base_cost'] * (multiplier ** (next_level + 1)))
                cost_increase = ((next_cost / current_cost) - 1) * 100
                cost_text = f"Cost increases by {cost_increase:.0f}% per level"
            else:
                cost_text = "Cost increases by 20-50% per level"

            button_widgets['cost_info_label'].config(text=cost_text)

def update_house_stats_display():
    """Update only the stats display at the top of house management"""
    if current_interface == "house":
        # Find and update the stats display widgets
        for widget in root.winfo_children():
            if hasattr(widget, 'winfo_class') and widget.winfo_class() == 'Frame':
                if widget.cget('bg') == '#0f1419':  # House management frame
                    # Find stats frame and update currency and bonus displays
                    for child in widget.winfo_children():
                        if hasattr(child, 'cget') and child.cget('bg') == '#2c3e50':  # Stats frame
                            for stats_child in child.winfo_children():
                                for label in stats_child.winfo_children():
                                    if hasattr(label, 'cget') and 'Coins:' in label.cget('text'):
                                        label.config(text=f"💰 Coins: {currency:,}")
                                    elif hasattr(label, 'cget') and 'House Bonus:' in label.cget('text'):
                                        label.config(text=f"🏠 House Bonus: +{house_bonus_power:,} Power")
                    break

def open_house_management():
    global current_interface, house_button_widgets
    current_interface = "house"

    # Clear previous widget references
    house_button_widgets.clear()

    # Hide main game interface
    for widget in root.winfo_children():
        widget.pack_forget()

    # Create full-screen house management interface
    house_frame = tk.Frame(root, bg="#0f1419")
    house_frame.pack(fill="both", expand=True)

    # Header
    header_frame = tk.Frame(house_frame, bg="#1a2332", height=100)
    header_frame.pack(fill="x", pady=(0, 20))
    header_frame.pack_propagate(False)

    title_label = tk.Label(
        header_frame,
        text=get_text("house_management"),
        font=("Segoe UI", 32, "bold"),
        bg="#1a2332", fg="#f39c12"
    )
    title_label.pack(pady=30)

    # Stats panel
    stats_frame = tk.Frame(house_frame, bg="#2c3e50", height=80)
    stats_frame.pack(fill="x", padx=20, pady=(0, 20))
    stats_frame.pack_propagate(False)

    stats_left = tk.Frame(stats_frame, bg="#2c3e50")
    stats_left.pack(side="left", fill="both", expand=True)

    stats_right = tk.Frame(stats_frame, bg="#2c3e50")
    stats_right.pack(side="right", fill="both", expand=True)

    currency_display = tk.Label(
        stats_left,
        text=f"💰 {get_text('coins')}: {currency:,}",
        font=("Segoe UI", 18, "bold"),
        bg="#2c3e50", fg="#f39c12"
    )
    currency_display.pack(pady=20, side="left", padx=20)

    bonus_display = tk.Label(
        stats_right,
        text=f"🏠 {get_text('house_bonus')}: +{house_bonus_power:,} {get_text('power')}",
        font=("Segoe UI", 18, "bold"),
        bg="#2c3e50", fg="#2ecc71"
    )
    bonus_display.pack(pady=20, side="right", padx=20)

    # Main content area
    content_frame = tk.Frame(house_frame, bg="#0f1419")
    content_frame.pack(fill="both", expand=True, padx=20)

    # Scrollable house list
    canvas = tk.Canvas(content_frame, bg="#0f1419", highlightthickness=0)
    scrollbar = tk.Scrollbar(content_frame, orient="vertical", command=canvas.yview,
                             bg="#1a2332", troughcolor="#0f1419", activebackground="#2c3e50")
    scrollable_frame = tk.Frame(canvas, bg="#0f1419")

    def configure_scroll_region(event=None):
        canvas.configure(scrollregion=canvas.bbox("all"))
    scrollable_frame.bind("<Configure>", configure_scroll_region)

    canvas_window = canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")

    def configure_canvas_width(event=None):
        canvas_width = canvas.winfo_width()
        canvas.itemconfig(canvas_window, width=canvas_width)
    canvas.bind("<Configure>", configure_canvas_width)

    canvas.configure(yscrollcommand=scrollbar.set)
    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    # Create house buttons - use dynamic config for current language
    for house_id, name, color, description, base_cost, base_power in get_house_configs():
        create_house_button(scrollable_frame, house_id)

    # Footer with return button
    footer_frame = tk.Frame(house_frame, bg="#0f1419", height=80)
    footer_frame.pack(fill="x", side="bottom")
    footer_frame.pack_propagate(False)

    return_btn = tk.Button(
        footer_frame,
        text=f"← {get_text('return_to_game')}",
        font=("Segoe UI", 16, "bold"),
        bg="#e74c3c", fg="white",
        activebackground="#c0392b", activeforeground="white",
        command=lambda: return_to_main_game(),
        cursor="hand2",
        relief="raised",
        bd=4,
        padx=30
    )
    return_btn.pack(pady=20)

    root.after(100, configure_scroll_region)

def create_house_button(parent, house_id):
    house_data = houses[house_id]
    can_afford = currency >= house_data['cost']

    # Get translated name and description
    for h_id, name, color, description, b_cost, b_power in get_house_configs():
        if h_id == house_id:
            translated_name = name
            translated_description = description
            break
    else:
        # Fallback to stored data if not found
        translated_name = house_data['name']
        translated_description = house_data['description']

    # Main button frame
    button_frame = tk.Frame(parent, bg="#34495e", relief="raised", bd=2)
    button_frame.pack(fill="x", padx=10, pady=5)

    # Left side - House info
    info_frame = tk.Frame(button_frame, bg="#34495e")
    info_frame.pack(side="left", fill="both", expand=True, padx=15, pady=10)

    # House name and level
    name_label = tk.Label(
        info_frame,
        text=f"{translated_name} ({get_text('level')} {house_data['level']})",
        font=("Segoe UI", 14, "bold"),
        bg="#34495e",
        fg=house_data['color'] if can_afford else "#7f8c8d"
    )
    name_label.pack(anchor="w")

    # Store widget reference
    if house_id not in house_button_widgets:
        house_button_widgets[house_id] = {}
    house_button_widgets[house_id]['name_label'] = name_label

    # Description and power
    if house_data['level'] > 0:
        power_text = f"{get_text('power')}: +{house_data['power']:,} | {get_text('next')}: +{house_data['base_power']:,}"
        # Show cost progression
        current_cost = house_data['cost']
        level = house_data['level']
        if level <= 5:
            multiplier = 1.2
        elif level <= 15:
            multiplier = 1.3
        elif level <= 30:
            multiplier = 1.4
        else:
            multiplier = 1.5
        next_cost = int(house_data['base_cost'] * (multiplier ** (house_data['level'] + 1)))
        cost_increase = ((next_cost / current_cost) - 1) * 100
        cost_text = f"{get_text('cost_increases')} {cost_increase:.0f}% {get_text('per_level')}"
    else:
        power_text = f"{get_text('power')}: +{house_data['base_power']:,} {get_text('per_level')}"
        cost_text = f"{get_text('cost_increases')} 20-50% {get_text('per_level')}"

    desc_label = tk.Label(
        info_frame,
        text=f"{translated_description} | {power_text}",
        font=("Segoe UI", 10),
        bg="#34495e",
        fg="#bdc3c7" if can_afford else "#7f8c8d"
    )
    desc_label.pack(anchor="w")

    # Cost progression info
    cost_info_label = tk.Label(
        info_frame,
        text=cost_text,
        font=("Segoe UI", 8),
        bg="#34495e",
        fg="#95a5a6"
    )
    cost_info_label.pack(anchor="w")

    # Right side - Cost and buy button
    buy_frame = tk.Frame(button_frame, bg="#34495e")
    buy_frame.pack(side="right", padx=15, pady=10)

    cost_label = tk.Label(
        buy_frame,
        text=f"💰 {house_data['cost']:,}",
        font=("Segoe UI", 12, "bold"),
        bg="#34495e",
        fg="#f39c12" if can_afford else "#7f8c8d"
    )
    cost_label.pack()

    buy_button = tk.Button(
        buy_frame,
        text=get_text("upgrade") if house_data['level'] > 0 else get_text("buy"),
        font=("Segoe UI", 10, "bold"),
        bg=house_data['color'] if can_afford else "#7f8c8d",
        fg="white",
        activebackground="#2c3e50",
        command=lambda: buy_house(house_id),
        cursor="hand2" if can_afford else "arrow",
        state="normal" if can_afford else "disabled",
        relief="raised",
        bd=2,
        padx=15,
        pady=5
    )
    buy_button.pack(pady=(5, 0))

    # Store all widget references for individual updates
    house_button_widgets[house_id]['desc_label'] = desc_label
    house_button_widgets[house_id]['cost_info_label'] = cost_info_label
    house_button_widgets[house_id]['cost_label'] = cost_label
    house_button_widgets[house_id]['buy_button'] = buy_button

def create_house_button_main():
    house_button = tk.Button(
        root,
        text="🏠",
        font=("Segoe UI", 20, "bold"),
        bg="#27ae60",
        fg="white",
        activebackground="#219150",
        activeforeground="white",
        width=3,
        height=1,
        command=open_house_management,
        cursor="hand2",
        relief="flat",
        bd=2
    )
    house_button.place(x=70, y=10)

def create_achievements_button_main():
    achievements_button = tk.Button(
        root,
        text="🏆",
        font=("Segoe UI", 20, "bold"),
        bg="#9b59b6",
        fg="white",
        activebackground="#8e44ad",
        activeforeground="white",
        width=3,
        height=1,
        command=open_achievements_view,
        cursor="hand2",
        relief="flat",
        bd=2
    )
    achievements_button.place(x=130, y=10)

def create_shop_button_main():
    shop_button = tk.Button(
        root,
        text="🛒",
        font=("Segoe UI", 20, "bold"),
        bg="#e74c3c",
        fg="white",
        activebackground="#c0392b",
        activeforeground="white",
        width=3,
        height=1,
        command=open_shop,
        cursor="hand2",
        relief="flat",
        bd=2
    )
    shop_button.place(x=190, y=10)

def create_main_menu_flags(parent):
    """Create colored flag buttons on the main menu"""

    # Create a frame to hold the flags at the bottom
    flags_frame = tk.Frame(parent, bg="#0c0c0c")
    flags_frame.place(relx=0.5, rely=0.95, anchor="center")

    # British flag button with proper Union Jack design
    british_flag_frame = tk.Frame(flags_frame, bg="#012169", relief="raised", bd=2, cursor="hand2")
    british_flag_frame.pack(side="left", padx=10)

    # Create a canvas for the Union Jack pattern
    uk_canvas = tk.Canvas(british_flag_frame, width=60, height=40, bg="#012169", highlightthickness=0)
    uk_canvas.pack(padx=2, pady=2)

    # Draw the Union Jack pattern
    # White diagonal crosses (St. Andrew's Cross)
    uk_canvas.create_line(0, 0, 60, 40, fill="#FFFFFF", width=8)
    uk_canvas.create_line(60, 0, 0, 40, fill="#FFFFFF", width=8)

    # White horizontal and vertical crosses (St. George's Cross background)
    uk_canvas.create_line(30, 0, 30, 40, fill="#FFFFFF", width=12)
    uk_canvas.create_line(0, 20, 60, 20, fill="#FFFFFF", width=8)

    # Red diagonal crosses (St. Patrick's Cross)
    uk_canvas.create_line(0, 0, 60, 40, fill="#C8102E", width=4)
    uk_canvas.create_line(60, 0, 0, 40, fill="#C8102E", width=4)

    # Red horizontal and vertical crosses (St. George's Cross)
    uk_canvas.create_line(30, 0, 30, 40, fill="#C8102E", width=6)
    uk_canvas.create_line(0, 20, 60, 20, fill="#C8102E", width=4)

    # British flag label
    uk_label = tk.Label(british_flag_frame, text="UK", font=("Segoe UI", 10, "bold"),
                       bg="#012169", fg="white", width=8, height=1)
    uk_label.pack(pady=2)

    # French flag button with tricolor
    french_flag_frame = tk.Frame(flags_frame, bg="#FFFFFF", relief="raised", bd=2, cursor="hand2")
    french_flag_frame.pack(side="left", padx=10)

    # Create French tricolor
    french_colors_frame = tk.Frame(french_flag_frame, bg="#FFFFFF")
    french_colors_frame.pack(padx=2, pady=2)

    # Blue stripe
    fr_blue = tk.Frame(french_colors_frame, bg="#0055A4", width=20, height=30)
    fr_blue.pack(side="left")
    fr_blue.pack_propagate(False)

    # White stripe
    fr_white = tk.Frame(french_colors_frame, bg="#FFFFFF", width=20, height=30)
    fr_white.pack(side="left")
    fr_white.pack_propagate(False)

    # Red stripe
    fr_red = tk.Frame(french_colors_frame, bg="#EF4135", width=20, height=30)
    fr_red.pack(side="left")
    fr_red.pack_propagate(False)

    # French flag label
    fr_label = tk.Label(french_flag_frame, text="FR", font=("Segoe UI", 10, "bold"),
                       bg="#FFFFFF", fg="black", width=8, height=1)
    fr_label.pack(pady=2)

    # Bind click events to all parts of British flag
    def uk_click(event=None):
        select_british()

    british_flag_frame.bind("<Button-1>", uk_click)
    uk_canvas.bind("<Button-1>", uk_click)
    uk_label.bind("<Button-1>", uk_click)

    # Bind click events to all parts of French flag
    def fr_click(event=None):
        select_french()

    french_flag_frame.bind("<Button-1>", fr_click)
    french_colors_frame.bind("<Button-1>", fr_click)
    fr_blue.bind("<Button-1>", fr_click)
    fr_white.bind("<Button-1>", fr_click)
    fr_red.bind("<Button-1>", fr_click)
    fr_label.bind("<Button-1>", fr_click)

def select_british():
    """Handle British flag selection - switch to English"""
    global current_language
    print("British flag selected! 🇬🇧")
    current_language = "en"
    set_language("en")
    save_game()  # Save the language preference
    show_flag_notification(get_text("language_selected"), "🇬🇧")

def select_french():
    """Handle French flag selection - switch to French"""
    global current_language
    print("French flag selected! 🇫🇷")
    current_language = "fr"
    set_language("fr")
    save_game()  # Save the language preference
    show_flag_notification(get_text("language_selected"), "🇫🇷")

def show_flag_notification(language, flag):
    """Show a small notification when a flag is selected"""
    global current_achievement_popup

    # Remove previous notification if it exists
    if current_achievement_popup and current_achievement_popup.winfo_exists():
        current_achievement_popup.destroy()

    # Create small notification frame
    notification_frame = tk.Frame(root, bg="#34495e", relief="raised", bd=2)
    window_height = root.winfo_height()
    y_position = window_height - 100 if window_height > 100 else 20
    notification_frame.place(x=20, y=y_position, width=250, height=60)
    current_achievement_popup = notification_frame

    # Content
    content_frame = tk.Frame(notification_frame, bg="#34495e")
    content_frame.pack(padx=10, pady=10)

    flag_label = tk.Label(
        content_frame,
        text=flag,
        font=("Segoe UI", 16),
        bg="#34495e", fg="white"
    )
    flag_label.pack(side="left", padx=(0, 8))

    text_label = tk.Label(
        content_frame,
        text=f"Language: {language}",
        font=("Segoe UI", 12, "bold"),
        bg="#34495e", fg="white"
    )
    text_label.pack(side="left")

    # Auto-close after 2 seconds
    def auto_close():
        global current_achievement_popup
        if notification_frame.winfo_exists():
            notification_frame.destroy()
            if current_achievement_popup == notification_frame:
                current_achievement_popup = None

    root.after(2000, auto_close)

    # Click to close
    def close_notification(event=None):
        if notification_frame.winfo_exists():
            auto_close()

    notification_frame.bind("<Button-1>", close_notification)
    content_frame.bind("<Button-1>", close_notification)
    flag_label.bind("<Button-1>", close_notification)
    text_label.bind("<Button-1>", close_notification)

def open_shop():
    global current_interface, shop_items_frame, shop_switch_category_func, current_shop_tab
    current_interface = "shop"

    # Hide main game interface
    for widget in root.winfo_children():
        widget.pack_forget()

    # Create full-screen shop interface
    shop_frame = tk.Frame(root, bg="#1a1a2e")
    shop_frame.pack(fill="both", expand=True)

    # Header
    header_frame = tk.Frame(shop_frame, bg="#e74c3c", height=100)
    header_frame.pack(fill="x", pady=(0, 20))
    header_frame.pack_propagate(False)

    title_label = tk.Label(
        header_frame,
        text="🛒 SHOP",
        font=("Segoe UI", 32, "bold"),
        bg="#e74c3c", fg="white"
    )
    title_label.pack(pady=30)

    # Stats panel
    stats_frame = tk.Frame(shop_frame, bg="#2c3e50", height=80)
    stats_frame.pack(fill="x", padx=20, pady=(0, 20))
    stats_frame.pack_propagate(False)

    currency_display = tk.Label(
        stats_frame,
        text=f"💰 Coins: {currency:,}",
        font=("Segoe UI", 18, "bold"),
        bg="#2c3e50", fg="#f39c12"
    )
    currency_display.pack(pady=20)

    # Main content area
    content_frame = tk.Frame(shop_frame, bg="#1a1a2e")
    content_frame.pack(fill="both", expand=True, padx=20)

    # Shop categories
    categories_frame = tk.Frame(content_frame, bg="#2c3e50", height=60)
    categories_frame.pack(fill="x", pady=(0, 20))
    categories_frame.pack_propagate(False)

    # Category buttons
    current_category = tk.StringVar(value="auto_clickers")

    # Simple button approach with proper text formatting
    auto_clickers_btn = tk.Button(
        categories_frame,
        text=get_text("auto_clickers"),
        font=("Segoe UI", 14, "bold"),
        bg="#f39c12", fg="white",
        activebackground="#e67e22",
        command=lambda: switch_shop_category("auto_clickers"),
        cursor="hand2",
        relief="raised",
        bd=2,
        padx=25, pady=12
    )
    auto_clickers_btn.pack(side="left", pady=15, padx=(20, 10))

    multipliers_btn = tk.Button(
        categories_frame,
        text=get_text("multipliers"),
        font=("Segoe UI", 14, "bold"),
        bg="#9b59b6", fg="white",
        activebackground="#8e44ad",
        command=lambda: switch_shop_category("multipliers"),
        cursor="hand2",
        relief="raised",
        bd=2,
        padx=25, pady=12
    )
    multipliers_btn.pack(side="left", pady=15)

    # Shop items area with scrolling
    items_container = tk.Frame(content_frame, bg="#1a1a2e")
    items_container.pack(fill="both", expand=True)

    # Create canvas and scrollbar for scrolling
    items_canvas = tk.Canvas(items_container, bg="#1a1a2e", highlightthickness=0)
    items_scrollbar = tk.Scrollbar(items_container, orient="vertical", command=items_canvas.yview,
                                   bg="#34495e", troughcolor="#1a1a2e", activebackground="#e74c3c")
    items_frame = tk.Frame(items_canvas, bg="#1a1a2e")
    shop_items_frame = items_frame  # Store reference for refreshing

    def configure_items_scroll_region(event=None):
        items_canvas.configure(scrollregion=items_canvas.bbox("all"))

    items_frame.bind("<Configure>", configure_items_scroll_region)

    items_canvas_window = items_canvas.create_window((0, 0), window=items_frame, anchor="nw")

    def configure_items_canvas_width(event=None):
        canvas_width = items_canvas.winfo_width()
        items_canvas.itemconfig(items_canvas_window, width=canvas_width)

    items_canvas.bind("<Configure>", configure_items_canvas_width)

    items_canvas.configure(yscrollcommand=items_scrollbar.set)
    items_canvas.pack(side="left", fill="both", expand=True)
    items_scrollbar.pack(side="right", fill="y")

    # Bind mouse wheel scrolling
    def on_items_mousewheel(event):
        items_canvas.yview_scroll(int(-1*(event.delta/120)), "units")

    def bind_items_mousewheel(widget):
        def on_enter(event):
            items_canvas.bind_all("<MouseWheel>", on_items_mousewheel)
        def on_leave(event):
            items_canvas.unbind_all("<MouseWheel>")
        widget.bind('<Enter>', on_enter)
        widget.bind('<Leave>', on_leave)

    bind_items_mousewheel(items_canvas)

    def switch_shop_category(category):
        global current_shop_tab
        current_category.set(category)
        current_shop_tab = category  # Track current tab globally

        # Clear current items
        for widget in items_frame.winfo_children():
            widget.destroy()

        # Reset button colors to inactive
        auto_clickers_btn.config(bg="#7f8c8d", activebackground="#95a5a6")
        multipliers_btn.config(bg="#7f8c8d", activebackground="#95a5a6")

        # Update active button color and load items
        if category == "auto_clickers":
            auto_clickers_btn.config(bg="#f39c12", activebackground="#e67e22")
            load_auto_clicker_items()
        else:  # multipliers
            multipliers_btn.config(bg="#9b59b6", activebackground="#8e44ad")
            load_multiplier_items()

        # Update scroll region after loading items
        root.after(100, configure_items_scroll_region)

    # Store the switch function reference for refreshing
    shop_switch_category_func = switch_shop_category

    def load_auto_clicker_items():
        # Debug info frame
        debug_frame = tk.Frame(items_frame, bg="#34495e", relief="raised", bd=2)
        debug_frame.pack(fill="x", padx=10, pady=10)

        debug_label = tk.Label(
            debug_frame,
            text=get_text("auto_clicker_status"),
            font=("Segoe UI", 14, "bold"),
            bg="#34495e", fg="white"
        )
        debug_label.pack(pady=10)

        status_text = get_text("running") if auto_clicker_running else get_text("stopped")
        active_clickers = [name for clicker_id, data in auto_clickers.items()
                          if data['owned'] and data['active']
                          for _, name, _, _, _, _ in get_auto_clicker_configs()
                          if _ == clicker_id]

        status_label = tk.Label(
            debug_frame,
            text=f"{get_text('status')}: {status_text} | {get_text('active_clickers')}: {len(active_clickers)}",
            font=("Segoe UI", 12),
            bg="#34495e", fg="#bdc3c7"
        )
        status_label.pack(pady=(0, 10))

        # Test button
        test_btn = tk.Button(
            debug_frame,
            text=get_text("test_auto_clicker"),
            font=("Segoe UI", 12, "bold"),
            bg="#e67e22", fg="white",
            activebackground="#d35400",
            command=test_auto_clicker_system,
            cursor="hand2",
            relief="raised",
            bd=2,
            padx=20, pady=5
        )
        test_btn.pack(pady=(0, 10))

        # Auto Clickers - use dynamic config for current language
        for clicker_id, name, description, price, interval, icon in get_auto_clicker_configs():
            create_auto_clicker_item(items_frame, clicker_id, name, description, price, icon)

    def load_multiplier_items():
        # Permanent Multipliers
        for multiplier_id, data in multiplier_bonuses.items():
            # Get translated name and description
            bonus_percent = int(data['bonus'] * 100)
            if bonus_percent == 100:
                description = get_text("doubles_power")
            else:
                description = get_text("increases_power", bonus_percent)

            name = get_text("permanent_power", bonus_percent)
            create_multiplier_item(items_frame, multiplier_id, name, description, data['price'], "💎")

    # Initialize with auto clickers
    switch_shop_category("auto_clickers")

    # Footer with return button
    footer_frame = tk.Frame(shop_frame, bg="#1a1a2e", height=80)
    footer_frame.pack(fill="x", side="bottom")
    footer_frame.pack_propagate(False)

    return_btn = tk.Button(
        footer_frame,
        text="← Return to Game",
        font=("Segoe UI", 16, "bold"),
        bg="#e74c3c", fg="white",
        activebackground="#c0392b", activeforeground="white",
        command=lambda: return_to_main_game(),
        cursor="hand2",
        relief="raised",
        bd=4,
        padx=30
    )
    return_btn.pack(pady=20)

def create_shop_item(parent, name, description, price, icon):
    can_afford = currency >= price

    # Main item frame
    item_frame = tk.Frame(parent, bg="#34495e" if can_afford else "#7f8c8d", relief="raised", bd=2)
    item_frame.pack(fill="x", padx=10, pady=10)

    # Left side - Icon and info
    info_frame = tk.Frame(item_frame, bg="#34495e" if can_afford else "#7f8c8d")
    info_frame.pack(side="left", fill="both", expand=True, padx=15, pady=15)

    # Icon and name with proper alignment
    header_frame = tk.Frame(info_frame, bg="#34495e" if can_afford else "#7f8c8d")
    header_frame.pack(fill="x", pady=(0, 5))

    # Create a container for icon with fixed height
    icon_container = tk.Frame(header_frame, bg="#34495e" if can_afford else "#7f8c8d", width=40, height=30)
    icon_container.pack(side="left", padx=(0, 10))
    icon_container.pack_propagate(False)

    icon_label = tk.Label(
        icon_container,
        text=icon,
        font=("Segoe UI", 16),
        bg="#34495e" if can_afford else "#7f8c8d",
        fg="#f39c12" if can_afford else "#bdc3c7",
        anchor="center"
    )
    icon_label.place(relx=0.5, rely=0.5, anchor="center")

    name_label = tk.Label(
        header_frame,
        text=name,
        font=("Segoe UI", 16, "bold"),
        bg="#34495e" if can_afford else "#7f8c8d",
        fg="#ecf0f1" if can_afford else "#bdc3c7",
        anchor="w"
    )
    name_label.pack(side="left", fill="x", expand=True, pady=(5, 0))

    # Description
    desc_label = tk.Label(
        info_frame,
        text=description,
        font=("Segoe UI", 11),
        bg="#34495e" if can_afford else "#7f8c8d",
        fg="#bdc3c7" if can_afford else "#95a5a6",
        wraplength=400
    )
    desc_label.pack(anchor="w", pady=(5, 0))

    # Right side - Price and buy button
    buy_frame = tk.Frame(item_frame, bg="#34495e" if can_afford else "#7f8c8d")
    buy_frame.pack(side="right", padx=15, pady=15)

    price_label = tk.Label(
        buy_frame,
        text=f"💰 {price:,}",
        font=("Segoe UI", 14, "bold"),
        bg="#34495e" if can_afford else "#7f8c8d",
        fg="#f39c12" if can_afford else "#7f8c8d"
    )
    price_label.pack()

    buy_button = tk.Button(
        buy_frame,
        text="Buy",
        font=("Segoe UI", 12, "bold"),
        bg="#27ae60" if can_afford else "#7f8c8d",
        fg="white",
        activebackground="#229954",
        command=lambda: buy_shop_item(name, price),
        cursor="hand2" if can_afford else "arrow",
        state="normal" if can_afford else "disabled",
        relief="raised",
        bd=2,
        padx=20,
        pady=5
    )
    buy_button.pack(pady=(10, 0))

def create_auto_clicker_item(parent, clicker_id, name, description, price, icon):
    clicker_data = auto_clickers[clicker_id]
    can_afford = currency >= price and not clicker_data['owned']
    is_owned = clicker_data['owned']
    is_active = clicker_data['active'] if is_owned else False

    # Main item frame
    bg_color = "#27ae60" if is_owned else ("#34495e" if can_afford else "#7f8c8d")
    item_frame = tk.Frame(parent, bg=bg_color, relief="raised", bd=2)
    item_frame.pack(fill="x", padx=10, pady=10)

    # Left side - Icon and info
    info_frame = tk.Frame(item_frame, bg=bg_color)
    info_frame.pack(side="left", fill="both", expand=True, padx=15, pady=15)

    # Icon and name with proper alignment
    header_frame = tk.Frame(info_frame, bg=bg_color)
    header_frame.pack(fill="x", pady=(0, 5))

    # Create a container for icon with fixed height
    icon_container = tk.Frame(header_frame, bg=bg_color, width=40, height=30)
    icon_container.pack(side="left", padx=(0, 10))
    icon_container.pack_propagate(False)

    icon_label = tk.Label(
        icon_container,
        text=icon,
        font=("Segoe UI", 16),
        bg=bg_color,
        fg="white",
        anchor="center"
    )
    icon_label.place(relx=0.5, rely=0.5, anchor="center")

    name_label = tk.Label(
        header_frame,
        text=name,
        font=("Segoe UI", 16, "bold"),
        bg=bg_color,
        fg="white",
        anchor="w"
    )
    name_label.pack(side="left", fill="x", expand=True, pady=(5, 0))

    # Status indicator
    if is_owned:
        status_text = f"🟢 {get_text('active')}" if is_active else f"🔴 {get_text('inactive')}"
        status_label = tk.Label(
            header_frame,
            text=status_text,
            font=("Segoe UI", 10, "bold"),
            bg=bg_color,
            fg="white"
        )
        status_label.pack(side="right")

    # Description with click rate - use translated description
    clicks_per_sec = 1.0 / clicker_data['interval']
    # The description parameter already contains the translated text from get_text()
    full_description = f"{description} ({clicks_per_sec:.1f} {get_text('clicks_per_sec')})"

    desc_label = tk.Label(
        info_frame,
        text=full_description,
        font=("Segoe UI", 11),
        bg=bg_color,
        fg="white",
        wraplength=400
    )
    desc_label.pack(anchor="w", pady=(5, 0))

    # Right side - Price and buttons
    button_frame = tk.Frame(item_frame, bg=bg_color)
    button_frame.pack(side="right", padx=15, pady=15)

    if not is_owned:
        # Show price and buy button
        price_label = tk.Label(
            button_frame,
            text=f"💰 {price:,}",
            font=("Segoe UI", 14, "bold"),
            bg=bg_color,
            fg="white"
        )
        price_label.pack()

        buy_button = tk.Button(
            button_frame,
            text=get_text("buy"),
            font=("Segoe UI", 12, "bold"),
            bg="#f39c12" if can_afford else "#7f8c8d",
            fg="white",
            activebackground="#e67e22",
            command=lambda: purchase_auto_clicker(clicker_id),
            cursor="hand2" if can_afford else "arrow",
            state="normal" if can_afford else "disabled",
            relief="raised",
            bd=2,
            padx=20,
            pady=5
        )
        buy_button.pack(pady=(10, 0))
    else:
        # Show toggle button
        toggle_button = tk.Button(
            button_frame,
            text=get_text("turn_off") if is_active else get_text("turn_on"),
            font=("Segoe UI", 12, "bold"),
            bg="#e74c3c" if is_active else "#27ae60",
            fg="white",
            activebackground="#c0392b" if is_active else "#229954",
            command=lambda: toggle_auto_clicker_and_refresh(clicker_id),
            cursor="hand2",
            relief="raised",
            bd=2,
            padx=20,
            pady=5
        )
        toggle_button.pack()

# Flash the minigame buttons to draw attention (disabled/no-op)
def flash_minigame_buttons(times=6, interval=150):
    # Intentionally do nothing to avoid any flashing side-effects
    return


def purchase_auto_clicker(clicker_id):
    if buy_auto_clicker(clicker_id):
        # Just refresh the current auto clickers tab instead of the whole shop
        refresh_current_shop_tab()

def toggle_auto_clicker_and_refresh(clicker_id):
    toggle_auto_clicker(clicker_id)
    # Just refresh the current auto clickers tab instead of the whole shop
    refresh_current_shop_tab()

def create_multiplier_item(parent, multiplier_id, name, description, price, icon):
    multiplier_data = multiplier_bonuses[multiplier_id]
    can_afford = currency >= price and not multiplier_data['purchased']
    is_purchased = multiplier_data['purchased']

    # Main item frame
    bg_color = "#27ae60" if is_purchased else ("#34495e" if can_afford else "#7f8c8d")
    item_frame = tk.Frame(parent, bg=bg_color, relief="raised", bd=2)
    item_frame.pack(fill="x", padx=10, pady=10)

    # Left side - Icon and info
    info_frame = tk.Frame(item_frame, bg=bg_color)
    info_frame.pack(side="left", fill="both", expand=True, padx=15, pady=15)

    # Icon and name with proper alignment
    header_frame = tk.Frame(info_frame, bg=bg_color)
    header_frame.pack(fill="x", pady=(0, 5))

    # Create a container for icon with fixed height
    icon_container = tk.Frame(header_frame, bg=bg_color, width=40, height=30)
    icon_container.pack(side="left", padx=(0, 10))
    icon_container.pack_propagate(False)

    icon_label = tk.Label(
        icon_container,
        text=icon,
        font=("Segoe UI", 16),
        bg=bg_color,
        fg="white",
        anchor="center"
    )
    icon_label.place(relx=0.5, rely=0.5, anchor="center")

    name_label = tk.Label(
        header_frame,
        text=name,
        font=("Segoe UI", 16, "bold"),
        bg=bg_color,
        fg="white",
        anchor="w"
    )
    name_label.pack(side="left", fill="x", expand=True, pady=(5, 0))

    # Status indicator
    if is_purchased:
        status_text = get_text("status_purchased")
        status_label = tk.Label(
            header_frame,
            text=status_text,
            font=("Segoe UI", 10, "bold"),
            bg=bg_color,
            fg="white"
        )
        status_label.pack(side="right")

    # Description
    desc_label = tk.Label(
        info_frame,
        text=description,
        font=("Segoe UI", 11),
        bg=bg_color,
        fg="white",
        wraplength=400
    )
    desc_label.pack(anchor="w", pady=(5, 0))

    # Right side - Price and buttons
    button_frame = tk.Frame(item_frame, bg=bg_color)
    button_frame.pack(side="right", padx=15, pady=15)

    if not is_purchased:
        # Show price and buy button
        price_label = tk.Label(
            button_frame,
            text=f"💰 {price:,}",
            font=("Segoe UI", 14, "bold"),
            bg=bg_color,
            fg="white"
        )
        price_label.pack()

        buy_button = tk.Button(
            button_frame,
            text=get_text("buy"),
            font=("Segoe UI", 12, "bold"),
            bg="#f39c12" if can_afford else "#7f8c8d",
            fg="white",
            activebackground="#e67e22",
            command=lambda: purchase_multiplier(multiplier_id),
            cursor="hand2" if can_afford else "arrow",
            state="normal" if can_afford else "disabled",
            relief="raised",
            bd=2,
            padx=20,
            pady=5
        )
        buy_button.pack(pady=(10, 0))
    else:
        # Show purchased status
        purchased_label = tk.Label(
            button_frame,
            text=get_text("owned"),
            font=("Segoe UI", 12, "bold"),
            bg=bg_color,
            fg="white"
        )
        purchased_label.pack()

def refresh_current_shop_tab():
    """Refresh only the current shop tab without changing tabs"""
    global shop_switch_category_func, current_shop_tab
    if shop_switch_category_func:
        shop_switch_category_func(current_shop_tab)

def purchase_multiplier(multiplier_id):
    if buy_multiplier(multiplier_id):
        # Just refresh the current multipliers tab instead of the whole shop
        refresh_current_shop_tab()

def buy_shop_item(item_name, price):
    global currency
    if currency >= price:
        currency -= price
        # Here you would implement the actual item effects
        # For now, just show a success message
        print(f"Purchased {item_name} for {price:,} coins!")
        update_all_displays()
        save_game()
        # Refresh the shop to update prices and affordability
        open_shop()
    else:
        print("Not enough coins!")

def open_achievements_view():
    global current_interface
    current_interface = "achievements"

    # Hide main game interface
    for widget in root.winfo_children():
        widget.pack_forget()

    # Create full-screen achievements interface
    achievements_frame = tk.Frame(root, bg="#2c3e50")
    achievements_frame.pack(fill="both", expand=True)

    # Header
    header_frame = tk.Frame(achievements_frame, bg="#8e44ad", height=100)
    header_frame.pack(fill="x", pady=(0, 20))
    header_frame.pack_propagate(False)

    title_label = tk.Label(
        header_frame,
        text=get_text("achievements"),
        font=("Segoe UI", 32, "bold"),
        bg="#8e44ad", fg="white"
    )
    title_label.pack(pady=30)

    # Stats panel
    stats_frame = tk.Frame(achievements_frame, bg="#34495e", height=80)
    stats_frame.pack(fill="x", padx=20, pady=(0, 20))
    stats_frame.pack_propagate(False)

    # Calculate stats for all types
    upgrade_unlocked = sum(1 for ach in achievements.values() if ach['unlocked'])
    upgrade_total = len(achievements)
    house_unlocked = sum(1 for ach in house_achievements.values() if ach['unlocked'])
    house_total = len(house_achievements)
    level_unlocked = sum(1 for ach in level_achievements.values() if ach['unlocked'])
    level_total = len(level_achievements)
    house_level_unlocked = sum(1 for ach in house_level_achievements.values() if ach['unlocked'])
    house_level_total = len(house_level_achievements)
    total_unlocked = upgrade_unlocked + house_unlocked + level_unlocked + house_level_unlocked
    total_achievements = upgrade_total + house_total + level_total + house_level_total

    # Stats display
    stats_left = tk.Frame(stats_frame, bg="#34495e")
    stats_left.pack(side="left", fill="both", expand=True)

    stats_right = tk.Frame(stats_frame, bg="#34495e")
    stats_right.pack(side="right", fill="both", expand=True)

    total_stats_label = tk.Label(
        stats_left,
        text=f"🏆 {get_text('total')}: {total_unlocked}/{total_achievements} ({total_unlocked/total_achievements*100:.1f}%)",
        font=("Segoe UI", 16, "bold"),
        bg="#34495e", fg="#f39c12"
    )
    total_stats_label.pack(pady=15, side="left", padx=20)

    upgrade_stats_label = tk.Label(
        stats_right,
        text=f"⚡ {get_text('upgrades')}: {upgrade_unlocked}/{upgrade_total} | 🏠 {get_text('houses')}: {house_unlocked}/{house_total}",
        font=("Segoe UI", 12),
        bg="#34495e", fg="#bdc3c7"
    )
    upgrade_stats_label.pack(pady=10, side="right", padx=20)

    level_stats_label = tk.Label(
        stats_right,
        text=f"⭐ {get_text('levels')}: {level_unlocked}/{level_total} | 🏰 {get_text('house_levels')}: {house_level_unlocked}/{house_level_total}",
        font=("Segoe UI", 12),
        bg="#34495e", fg="#bdc3c7"
    )
    level_stats_label.pack(pady=10, side="right", padx=20)

    # Search/Filter frame
    search_frame = tk.Frame(achievements_frame, bg="#2c3e50", height=50)
    search_frame.pack(fill="x", padx=20, pady=(0, 10))
    search_frame.pack_propagate(False)

    search_label = tk.Label(
        search_frame,
        text=get_text("filter"),
        font=("Segoe UI", 12, "bold"),
        bg="#2c3e50", fg="#bdc3c7"
    )
    search_label.pack(side="left", pady=15, padx=(20, 10))

    search_var = tk.StringVar()
    search_entry = tk.Entry(
        search_frame,
        textvariable=search_var,
        font=("Segoe UI", 12),
        bg="#34495e", fg="white",
        insertbackground="white",
        relief="flat",
        bd=5,
        width=30
    )
    search_entry.pack(side="left", pady=15, padx=(0, 10))

    def on_search_change(*args):
        current_page.set(1)  # Reset to first page when searching
        load_page(current_tab.get())

    search_var.trace('w', on_search_change)

    # Show only unlocked filter
    show_unlocked_only = tk.BooleanVar(value=False)
    unlocked_check = tk.Checkbutton(
        search_frame,
        text=get_text("show_only_unlocked"),
        variable=show_unlocked_only,
        font=("Segoe UI", 10),
        bg="#2c3e50", fg="#bdc3c7",
        selectcolor="#34495e",
        activebackground="#2c3e50",
        activeforeground="#bdc3c7",
        command=lambda: (current_page.set(1), load_page(current_tab.get()))
    )
    unlocked_check.pack(side="left", pady=15, padx=(10, 0))

    # Tab system
    tab_frame = tk.Frame(achievements_frame, bg="#2c3e50", height=100)
    tab_frame.pack(fill="x", padx=20, pady=(0, 10))
    tab_frame.pack_propagate(False)

    # Tab buttons - First row
    tab_row1 = tk.Frame(tab_frame, bg="#2c3e50")
    tab_row1.pack(fill="x", pady=5)

    # Tab buttons - Second row
    tab_row2 = tk.Frame(tab_frame, bg="#2c3e50")
    tab_row2.pack(fill="x", pady=5)

    # Tab buttons
    current_tab = tk.StringVar(value="upgrades")

    upgrade_tab_btn = tk.Button(
        tab_row1,
        text=get_text("upgrades_tab"),
        font=("Segoe UI", 12, "bold"),
        bg="#f39c12", fg="white",
        activebackground="#e67e22",
        command=lambda: switch_tab("upgrades"),
        cursor="hand2",
        relief="raised",
        bd=2,
        padx=15
    )
    upgrade_tab_btn.pack(side="left", pady=5, padx=(0, 10))

    house_tab_btn = tk.Button(
        tab_row1,
        text=get_text("houses_tab"),
        font=("Segoe UI", 12, "bold"),
        bg="#27ae60", fg="white",
        activebackground="#229954",
        command=lambda: switch_tab("houses"),
        cursor="hand2",
        relief="raised",
        bd=2,
        padx=15
    )
    house_tab_btn.pack(side="left", pady=5, padx=(0, 10))

    level_tab_btn = tk.Button(
        tab_row2,
        text=get_text("upgrade_levels"),
        font=("Segoe UI", 12, "bold"),
        bg="#9b59b6", fg="white",
        activebackground="#8e44ad",
        command=lambda: switch_tab("levels"),
        cursor="hand2",
        relief="raised",
        bd=2,
        padx=15
    )
    level_tab_btn.pack(side="left", pady=5, padx=(0, 10))

    house_level_tab_btn = tk.Button(
        tab_row2,
        text=get_text("house_levels_tab"),
        font=("Segoe UI", 12, "bold"),
        bg="#e67e22", fg="white",
        activebackground="#d35400",
        command=lambda: switch_tab("house_levels"),
        cursor="hand2",
        relief="raised",
        bd=2,
        padx=15
    )
    house_level_tab_btn.pack(side="left", pady=5)

    # Main content area
    content_frame = tk.Frame(achievements_frame, bg="#2c3e50")
    content_frame.pack(fill="both", expand=True, padx=20)

    # Scrollable achievements list
    canvas = tk.Canvas(content_frame, bg="#2c3e50", highlightthickness=0)
    scrollbar = tk.Scrollbar(content_frame, orient="vertical", command=canvas.yview,
                             bg="#34495e", troughcolor="#2c3e50", activebackground="#8e44ad")
    scrollable_frame = tk.Frame(canvas, bg="#2c3e50")

    def configure_scroll_region(event=None):
        canvas.configure(scrollregion=canvas.bbox("all"))
    scrollable_frame.bind("<Configure>", configure_scroll_region)

    canvas_window = canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")

    def configure_canvas_width(event=None):
        canvas_width = canvas.winfo_width()
        canvas.itemconfig(canvas_window, width=canvas_width)
    canvas.bind("<Configure>", configure_canvas_width)

    canvas.configure(yscrollcommand=scrollbar.set)
    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    # Pagination variables
    current_page = tk.IntVar(value=1)
    items_per_page = 20  # Show only 20 achievements per page

    def get_achievement_data(tab_type):
        """Get filtered achievement data for the current tab"""
        search_text = search_var.get().lower()
        show_only_unlocked = show_unlocked_only.get()

        all_data = []
        if tab_type == "upgrades":
            for upgrade_id, name, description, upgrade_name in get_achievement_configs():
                if show_only_unlocked and not achievements[upgrade_id]['unlocked']:
                    continue
                if search_text and search_text not in name.lower() and search_text not in description.lower():
                    continue
                all_data.append((upgrade_id, name, description, upgrade_name, "upgrade"))
        elif tab_type == "houses":
            for house_id, name, description, house_name in house_achievement_configs:
                if show_only_unlocked and not house_achievements[house_id]['unlocked']:
                    continue
                if search_text and search_text not in name.lower() and search_text not in description.lower():
                    continue
                all_data.append((house_id, name, description, house_name, "house"))
        elif tab_type == "levels":
            for achievement_id, name, description, upgrade_id, level, upgrade_name in level_achievement_configs:
                if show_only_unlocked and not level_achievements[achievement_id]['unlocked']:
                    continue
                if search_text and search_text not in name.lower() and search_text not in description.lower():
                    continue
                all_data.append((achievement_id, name, description, f"{upgrade_name} Level {level}", "level"))
        else:  # house_levels
            for achievement_id, name, description, house_id, level, house_name in house_level_achievement_configs:
                if show_only_unlocked and not house_level_achievements[achievement_id]['unlocked']:
                    continue
                if search_text and search_text not in name.lower() and search_text not in description.lower():
                    continue
                all_data.append((achievement_id, name, description, f"{house_name} Level {level}", "house_level"))

        return all_data

    def update_pagination_info(tab_type, total_items):
        """Update pagination information"""
        total_pages = (total_items + items_per_page - 1) // items_per_page
        page_info_label.config(text=f"{get_text('page')} {current_page.get()} {get_text('of')} {total_pages} ({total_items} {get_text('total_items')})")

        # Update button states
        prev_btn.config(state="normal" if current_page.get() > 1 else "disabled")
        next_btn.config(state="normal" if current_page.get() < total_pages else "disabled")

    def switch_tab(tab_type):
        current_tab.set(tab_type)
        current_page.set(1)  # Reset to first page

        # Reset all tab button colors
        upgrade_tab_btn.config(bg="#7f8c8d", activebackground="#95a5a6")
        house_tab_btn.config(bg="#7f8c8d", activebackground="#95a5a6")
        level_tab_btn.config(bg="#7f8c8d", activebackground="#95a5a6")
        house_level_tab_btn.config(bg="#7f8c8d", activebackground="#95a5a6")

        # Update active tab button color
        if tab_type == "upgrades":
            upgrade_tab_btn.config(bg="#f39c12", activebackground="#e67e22")
        elif tab_type == "houses":
            house_tab_btn.config(bg="#27ae60", activebackground="#229954")
        elif tab_type == "levels":
            level_tab_btn.config(bg="#9b59b6", activebackground="#8e44ad")
        else:  # house_levels
            house_level_tab_btn.config(bg="#e67e22", activebackground="#d35400")

        load_page(tab_type)

    def load_page(tab_type):
        """Load only the achievements for the current page"""
        # Clear current content
        for widget in scrollable_frame.winfo_children():
            widget.destroy()

        # Get achievement data
        achievement_data = get_achievement_data(tab_type)
        total_items = len(achievement_data)

        # Calculate page bounds
        start_idx = (current_page.get() - 1) * items_per_page
        end_idx = min(start_idx + items_per_page, total_items)

        # Create only the achievements for this page
        for i in range(start_idx, end_idx):
            achievement_id, name, description, display_name, ach_type = achievement_data[i]

            if ach_type == "upgrade":
                create_achievement_entry(scrollable_frame, achievement_id, "upgrade")
            elif ach_type == "house":
                create_house_achievement_entry(scrollable_frame, achievement_id)
            elif ach_type == "level":
                create_level_achievement_entry(scrollable_frame, achievement_id, "level")
            else:  # house_level
                create_level_achievement_entry(scrollable_frame, achievement_id, "house_level")

        # Update pagination info
        update_pagination_info(tab_type, total_items)

        root.after(50, configure_scroll_region)

    def prev_page():
        if current_page.get() > 1:
            current_page.set(current_page.get() - 1)
            load_page(current_tab.get())

    def next_page():
        current_page.set(current_page.get() + 1)
        load_page(current_tab.get())

    # Add pagination controls
    pagination_frame = tk.Frame(achievements_frame, bg="#2c3e50", height=60)
    pagination_frame.pack(fill="x", padx=20, pady=(0, 10))
    pagination_frame.pack_propagate(False)

    prev_btn = tk.Button(
        pagination_frame,
        text=f"← {get_text('previous')}",
        font=("Segoe UI", 12, "bold"),
        bg="#34495e", fg="white",
        activebackground="#2c3e50",
        command=prev_page,
        cursor="hand2",
        relief="raised",
        bd=2,
        padx=20
    )
    prev_btn.pack(side="left", pady=15, padx=(20, 10))

    page_info_label = tk.Label(
        pagination_frame,
        text=f"{get_text('page')} 1 {get_text('of')} 1 (0 {get_text('total_items')})",
        font=("Segoe UI", 12),
        bg="#2c3e50", fg="#bdc3c7"
    )
    page_info_label.pack(side="left", expand=True, pady=15)

    next_btn = tk.Button(
        pagination_frame,
        text=f"{get_text('next')} →",
        font=("Segoe UI", 12, "bold"),
        bg="#34495e", fg="white",
        activebackground="#2c3e50",
        command=next_page,
        cursor="hand2",
        relief="raised",
        bd=2,
        padx=20
    )
    next_btn.pack(side="right", pady=15, padx=(10, 20))

    # Initialize with upgrade achievements
    switch_tab("upgrades")

    # Footer with return button
    footer_frame = tk.Frame(achievements_frame, bg="#2c3e50", height=80)
    footer_frame.pack(fill="x", side="bottom")
    footer_frame.pack_propagate(False)

    return_btn = tk.Button(
        footer_frame,
        text=f"← {get_text('return_to_game')}",
        font=("Segoe UI", 16, "bold"),
        bg="#e74c3c", fg="white",
        activebackground="#c0392b", activeforeground="white",
        command=lambda: return_to_main_game(),
        cursor="hand2",
        relief="raised",
        bd=4,
        padx=30
    )
    return_btn.pack(pady=20)

    root.after(100, configure_scroll_region)

def create_achievement_entry(parent, achievement_id, achievement_type="upgrade"):
    achievement_data = achievements[achievement_id]
    is_unlocked = achievement_data['unlocked']

    # Get translated name and description
    if achievement_type == "upgrade":
        for upgrade_id, name, description, upgrade_name in get_achievement_configs():
            if upgrade_id == achievement_id:
                translated_name = name
                translated_description = description
                translated_upgrade_name = upgrade_name
                break
        else:
            # Fallback to stored data if not found
            translated_name = achievement_data['name']
            translated_description = achievement_data['description']
            translated_upgrade_name = achievement_data['upgrade_name']
    else:
        # For other types, use stored data for now
        translated_name = achievement_data['name']
        translated_description = achievement_data['description']
        translated_upgrade_name = achievement_data.get('upgrade_name', achievement_data.get('house_name', ''))

    # Main entry frame
    entry_frame = tk.Frame(parent, bg="#34495e" if is_unlocked else "#7f8c8d", relief="raised", bd=2)
    entry_frame.pack(fill="x", padx=10, pady=5)

    # Left side - Achievement info
    info_frame = tk.Frame(entry_frame, bg="#34495e" if is_unlocked else "#7f8c8d")
    info_frame.pack(side="left", fill="both", expand=True, padx=15, pady=10)

    # Achievement name
    name_label = tk.Label(
        info_frame,
        text=translated_name,
        font=("Segoe UI", 14, "bold"),
        bg="#34495e" if is_unlocked else "#7f8c8d",
        fg="#f39c12" if is_unlocked else "#bdc3c7"
    )
    name_label.pack(anchor="w")

    # Achievement description
    desc_label = tk.Label(
        info_frame,
        text=translated_description,
        font=("Segoe UI", 10),
        bg="#34495e" if is_unlocked else "#7f8c8d",
        fg="#ecf0f1" if is_unlocked else "#95a5a6"
    )
    desc_label.pack(anchor="w")

    # Upgrade requirement
    req_label = tk.Label(
        info_frame,
        text=f"{get_text('requirement')}: {get_text('purchase')} {translated_upgrade_name}",
        font=("Segoe UI", 9, "italic"),
        bg="#34495e" if is_unlocked else "#7f8c8d",
        fg="#bdc3c7" if is_unlocked else "#95a5a6"
    )
    req_label.pack(anchor="w")

    # Right side - Status
    status_frame = tk.Frame(entry_frame, bg="#34495e" if is_unlocked else "#7f8c8d")
    status_frame.pack(side="right", padx=15, pady=10)

    if is_unlocked:
        status_label = tk.Label(
            status_frame,
            text=f"🏆\n{get_text('unlocked')}",
            font=("Segoe UI", 12, "bold"),
            bg="#34495e",
            fg="#27ae60",
            justify="center"
        )

        if achievement_data['unlock_time']:
            import datetime
            unlock_date = datetime.datetime.fromtimestamp(achievement_data['unlock_time'])
            date_label = tk.Label(
                status_frame,
                text=unlock_date.strftime("%m/%d/%Y"),
                font=("Segoe UI", 8),
                bg="#34495e",
                fg="#95a5a6"
            )
            date_label.pack()
    else:
        status_label = tk.Label(
            status_frame,
            text=f"🔒\n{get_text('locked')}",
            font=("Segoe UI", 12, "bold"),
            bg="#7f8c8d",
            fg="#95a5a6",
            justify="center"
        )

    status_label.pack()

def create_level_achievement_entry(parent, achievement_id, achievement_type):
    if achievement_type == "level":
        achievement_data = level_achievements[achievement_id]
    else:  # house_level
        achievement_data = house_level_achievements[achievement_id]

    is_unlocked = achievement_data['unlocked']

    # Main entry frame
    entry_frame = tk.Frame(parent, bg="#34495e" if is_unlocked else "#7f8c8d", relief="raised", bd=2)
    entry_frame.pack(fill="x", padx=10, pady=5)

    # Left side - Achievement info
    info_frame = tk.Frame(entry_frame, bg="#34495e" if is_unlocked else "#7f8c8d")
    info_frame.pack(side="left", fill="both", expand=True, padx=15, pady=10)

    # Achievement name
    name_color = "#9b59b6" if achievement_type == "level" else "#e67e22"
    name_label = tk.Label(
        info_frame,
        text=achievement_data['name'],
        font=("Segoe UI", 14, "bold"),
        bg="#34495e" if is_unlocked else "#7f8c8d",
        fg=name_color if is_unlocked else "#bdc3c7"
    )
    name_label.pack(anchor="w")

    # Achievement description
    desc_label = tk.Label(
        info_frame,
        text=achievement_data['description'],
        font=("Segoe UI", 10),
        bg="#34495e" if is_unlocked else "#7f8c8d",
        fg="#ecf0f1" if is_unlocked else "#95a5a6"
    )
    desc_label.pack(anchor="w")

    # Requirement
    if achievement_type == "level":
        req_text = get_text("level_requirement", achievement_data['level'], achievement_data['upgrade_name'])
    else:
        req_text = get_text("house_level_requirement", achievement_data['house_name'], achievement_data['level'])

    req_label = tk.Label(
        info_frame,
        text=req_text,
        font=("Segoe UI", 9, "italic"),
        bg="#34495e" if is_unlocked else "#7f8c8d",
        fg="#bdc3c7" if is_unlocked else "#95a5a6"
    )
    req_label.pack(anchor="w")

    # Right side - Status
    status_frame = tk.Frame(entry_frame, bg="#34495e" if is_unlocked else "#7f8c8d")
    status_frame.pack(side="right", padx=15, pady=10)

    if is_unlocked:
        status_icon = "⭐" if achievement_type == "level" else "🏰"
        status_label = tk.Label(
            status_frame,
            text=f"{status_icon}\nUNLOCKED",
            font=("Segoe UI", 12, "bold"),
            bg="#34495e",
            fg=name_color,
            justify="center"
        )

        if achievement_data['unlock_time']:
            import datetime
            unlock_date = datetime.datetime.fromtimestamp(achievement_data['unlock_time'])
            date_label = tk.Label(
                status_frame,
                text=unlock_date.strftime("%m/%d/%Y"),
                font=("Segoe UI", 8),
                bg="#34495e",
                fg="#95a5a6"
            )
            date_label.pack()
    else:
        status_label = tk.Label(
            status_frame,
            text="🔒\nLOCKED",
            font=("Segoe UI", 12, "bold"),
            bg="#7f8c8d",
            fg="#95a5a6",
            justify="center"
        )

    status_label.pack()

def create_house_achievement_entry(parent, house_id):
    achievement_data = house_achievements[house_id]
    is_unlocked = achievement_data['unlocked']

    # Main entry frame
    entry_frame = tk.Frame(parent, bg="#34495e" if is_unlocked else "#7f8c8d", relief="raised", bd=2)
    entry_frame.pack(fill="x", padx=10, pady=5)

    # Left side - Achievement info
    info_frame = tk.Frame(entry_frame, bg="#34495e" if is_unlocked else "#7f8c8d")
    info_frame.pack(side="left", fill="both", expand=True, padx=15, pady=10)

    # Achievement name
    name_label = tk.Label(
        info_frame,
        text=achievement_data['name'],
        font=("Segoe UI", 14, "bold"),
        bg="#34495e" if is_unlocked else "#7f8c8d",
        fg="#27ae60" if is_unlocked else "#bdc3c7"
    )
    name_label.pack(anchor="w")

    # Achievement description
    desc_label = tk.Label(
        info_frame,
        text=achievement_data['description'],
        font=("Segoe UI", 10),
        bg="#34495e" if is_unlocked else "#7f8c8d",
        fg="#ecf0f1" if is_unlocked else "#95a5a6"
    )
    desc_label.pack(anchor="w")

    # House requirement
    req_label = tk.Label(
        info_frame,
        text=get_text("build_requirement", achievement_data['house_name']),
        font=("Segoe UI", 9, "italic"),
        bg="#34495e" if is_unlocked else "#7f8c8d",
        fg="#bdc3c7" if is_unlocked else "#95a5a6"
    )
    req_label.pack(anchor="w")

    # Right side - Status
    status_frame = tk.Frame(entry_frame, bg="#34495e" if is_unlocked else "#7f8c8d")
    status_frame.pack(side="right", padx=15, pady=10)

    if is_unlocked:
        status_label = tk.Label(
            status_frame,
            text="🏠\nUNLOCKED",
            font=("Segoe UI", 12, "bold"),
            bg="#34495e",
            fg="#27ae60",
            justify="center"
        )

        if achievement_data['unlock_time']:
            import datetime
            unlock_date = datetime.datetime.fromtimestamp(achievement_data['unlock_time'])
            date_label = tk.Label(
                status_frame,
                text=unlock_date.strftime("%m/%d/%Y"),
                font=("Segoe UI", 8),
                bg="#34495e",
                fg="#95a5a6"
            )
            date_label.pack()
    else:
        status_label = tk.Label(
            status_frame,
            text="🔒\nLOCKED",
            font=("Segoe UI", 12, "bold"),
            bg="#7f8c8d",
            fg="#95a5a6",
            justify="center"
        )

    status_label.pack()

def return_to_main_game():
    global current_interface
    current_interface = "main"

    print("Debug: Returning to main game...")

    # Clear all widgets from root
    for widget in root.winfo_children():
        widget.destroy()

    # Reset global variables that might be broken
        coin_button = None

    print("Debug: Cleared widgets and reset globals")

    # Recreate the main game interface
    create_main_interface()
    print("Debug: Created main interface")

    update_all_displays()
    print("Debug: Updated displays")

    # Ensure minigame buttons are added
    # Removed auto minigame button rebuild to prevent visual flashing

def show_minigame_unlocked_message(message):
    msg = tk.Label(
        root, text=message,
        font=("Segoe UI", 18, "bold"),
        bg="#1a1a2e", fg="#00e6e6"
    )
    msg.place(relx=0.5, rely=0.18, anchor="center")
    root.after(2500, msg.destroy)

def open_minigame_window():
    global minigame_cooldown_until
    now = int(time.time())
    if now < minigame_cooldown_until:
        # Should not be possible, but double-check
        return

    # Hide main game interface
    for widget in root.winfo_children():
        widget.pack_forget()

    # Create full-screen minigame interface
    minigame_frame = tk.Frame(root, bg="#1a1a2e")
    minigame_frame.pack(fill="both", expand=True)

    # Add gradient-like header
    header_frame = tk.Frame(minigame_frame, bg="#16213e", height=100)
    header_frame.pack(fill="x", pady=(0, 30))
    header_frame.pack_propagate(False)

    title_label = tk.Label(
        header_frame,
        text=get_text("minigame1_title"),
        font=("Segoe UI", 32, "bold"),
        bg="#16213e", fg="#f39c12"
    )
    title_label.pack(pady=30)

    # Main content frame with border
    content_frame = tk.Frame(minigame_frame, bg="#222831", relief="raised", bd=3)
    content_frame.pack(fill="both", expand=True, padx=40, pady=(0, 30))

    instructions = tk.Label(
        content_frame,
        text=get_text("minigame1_instructions"),
        font=("Segoe UI", 14),
        bg="#222831", fg="#f1c40f",
        wraplength=700,
        justify="center"
    )
    instructions.pack(pady=30)

    score = [0]
    timer = [10]
    running = [False]
    countdown_job = [None]

    # Stats frame with decorative border
    stats_frame = tk.Frame(content_frame, bg="#2c3e50", relief="sunken", bd=2)
    stats_frame.pack(pady=20, padx=40, fill="x")

    score_label = tk.Label(
        stats_frame, text=get_text("minigame1_score", 0),
        font=("Segoe UI", 20, "bold"),
        bg="#2c3e50", fg="#00e6e6"
    )
    score_label.pack(pady=15)

    timer_label = tk.Label(
        stats_frame, text=get_text("minigame1_time", 10),
        font=("Segoe UI", 16),
        bg="#2c3e50", fg="#e74c3c"
    )
    timer_label.pack(pady=5)

    result_label = tk.Label(
        content_frame,
        text="",
        font=("Segoe UI", 14, "bold"),
        bg="#222831", fg="#2ecc71"
    )
    result_label.pack(pady=20)

    def click_action():
        if running[0]:
            score[0] += 1
            score_label.config(text=get_text("minigame1_score", score[0]))

    # Enhanced click button
    click_btn = tk.Button(
        content_frame,
        text=get_text("minigame1_click_button"),
        font=("Segoe UI", 24, "bold"),
        bg="#00adb5", fg="white",
        activebackground="#00d4aa", activeforeground="white",
        width=15, height=4,
        command=click_action,
        cursor="hand2",
        state="disabled",
        relief="raised",
        bd=4
    )
    click_btn.pack(pady=30)

    def end_game():
        running[0] = False
        click_btn.config(state="disabled")
        if countdown_job[0]:
            root.after_cancel(countdown_job[0])
            countdown_job[0] = None
        # MASSIVE reward: 15000 coins per click!
        reward = score[0] * 15000
        global currency, minigame_cooldown_until
        currency += reward
        # Set cooldown for 10 minutes (600 seconds)
        minigame_cooldown_until = int(time.time()) + 600
        update_all_displays()
        result_label.config(
            text=get_text("minigame1_result", score[0], reward),
            fg="#2ecc71",
            wraplength=700,
            justify="center"
        )
        save_game()
        # After closing, update minigame button state
        def after_close():
            return_to_main_game()
        close_btn.config(command=after_close)

    def countdown():
        if not running[0]:
            return
        if timer[0] > 0:
            timer[0] -= 1
            timer_label.config(text=get_text("minigame1_time", timer[0]))
            countdown_job[0] = root.after(1000, countdown)
        else:
            end_game()

    def start_game():
        if countdown_job[0]:
            root.after_cancel(countdown_job[0])
            countdown_job[0] = None
        score[0] = 0
        timer[0] = 10
        running[0] = True
        score_label.config(text=get_text("minigame1_score", 0))
        timer_label.config(text=get_text("minigame1_time", 10))
        result_label.config(text="")
        click_btn.config(state="normal")
        countdown()

    # Start the minigame immediately
    start_game()

    # Footer frame
    footer_frame = tk.Frame(minigame_frame, bg="#1a1a2e", height=80)
    footer_frame.pack(fill="x", side="bottom")
    footer_frame.pack_propagate(False)

    close_btn = tk.Button(
        footer_frame,
        text=get_text("return_to_game"),
        font=("Segoe UI", 16, "bold"),
        bg="#e74c3c", fg="white",
        activebackground="#c0392b", activeforeground="white",
        command=lambda: return_to_main_game(),
        cursor="hand2",
        relief="raised",
        bd=4,
        padx=30
    )
    close_btn.pack(pady=20)

def open_minigame2_window():
    global minigame2_cooldown_until
    now = int(time.time())
    if now < minigame2_cooldown_until:
        return

    # Hide main game interface
    for widget in root.winfo_children():
        widget.pack_forget()

    # Create full-screen minigame interface
    minigame_frame = tk.Frame(root, bg="#1a0d33")
    minigame_frame.pack(fill="both", expand=True)

    # Add gradient-like header
    header_frame = tk.Frame(minigame_frame, bg="#2d1b69", height=100)
    header_frame.pack(fill="x", pady=(0, 30))
    header_frame.pack_propagate(False)

    title_label = tk.Label(
        header_frame,
        text=get_text("minigame2_title"),
        font=("Segoe UI", 32, "bold"),
        bg="#2d1b69", fg="#ff6b6b"
    )
    title_label.pack(pady=30)

    # Main content frame with border
    content_frame = tk.Frame(minigame_frame, bg="#2d1b69", relief="raised", bd=3)
    content_frame.pack(fill="both", expand=True, padx=40, pady=(0, 30))

    instructions = tk.Label(
        content_frame,
        text=get_text("minigame2_instructions"),
        font=("Segoe UI", 14),
        bg="#2d1b69", fg="#ff6b6b",
        wraplength=700,
        justify="center"
    )
    instructions.pack(pady=30)

    score = [0]
    timer = [5]
    running = [False]
    countdown_job = [None]

    # Stats frame with decorative border
    stats_frame = tk.Frame(content_frame, bg="#4a2c85", relief="sunken", bd=2)
    stats_frame.pack(pady=20, padx=40, fill="x")

    score_label = tk.Label(
        stats_frame, text=get_text("minigame2_score", 0),
        font=("Segoe UI", 20, "bold"),
        bg="#4a2c85", fg="#ff6b6b"
    )
    score_label.pack(pady=15)

    timer_label = tk.Label(
        stats_frame, text=get_text("minigame2_time", 5),
        font=("Segoe UI", 16),
        bg="#4a2c85", fg="#e74c3c"
    )
    timer_label.pack(pady=5)

    result_label = tk.Label(
        content_frame,
        text="",
        font=("Segoe UI", 14, "bold"),
        bg="#2d1b69", fg="#2ecc71"
    )
    result_label.pack(pady=20)

    def click_action():
        if running[0]:
            score[0] += 1
            score_label.config(text=get_text("minigame2_score", score[0]))

    # Enhanced click button
    click_btn = tk.Button(
        content_frame,
        text=get_text("minigame2_click_button"),
        font=("Segoe UI", 24, "bold"),
        bg="#ff6b6b", fg="white",
        activebackground="#e55656", activeforeground="white",
        width=15, height=4,
        command=click_action,
        cursor="hand2",
        state="disabled",
        relief="raised",
        bd=4
    )
    click_btn.pack(pady=30)

    def end_game():
        running[0] = False
        click_btn.config(state="disabled")
        if countdown_job[0]:
            root.after_cancel(countdown_job[0])
            countdown_job[0] = None
        # Higher reward for speed: 100,000 coins per click!
        reward = score[0] * 100000
        global currency, minigame2_cooldown_until
        currency += reward
        minigame2_cooldown_until = int(time.time()) + 600  # 5 minute cooldown
        update_all_displays()
        result_label.config(
            text=get_text("minigame2_result", score[0], reward),
            fg="#2ecc71",
            wraplength=700,
            justify="center"
        )
        save_game()
        def after_close():
            return_to_main_game()
        close_btn.config(command=after_close)

    def countdown():
        if not running[0]:
            return
        if timer[0] > 0:
            timer[0] -= 1
            timer_label.config(text=get_text("minigame2_time", timer[0]))
            countdown_job[0] = root.after(1000, countdown)
        else:
            end_game()

    def start_game():
        if countdown_job[0]:
            root.after_cancel(countdown_job[0])
            countdown_job[0] = None
        score[0] = 0
        timer[0] = 5
        running[0] = True
        score_label.config(text=get_text("minigame2_score", 0))
        timer_label.config(text=get_text("minigame2_time", 5))
        result_label.config(text="")
        click_btn.config(state="normal")
        countdown()

    start_game()

    # Footer frame
    footer_frame = tk.Frame(minigame_frame, bg="#1a0d33", height=80)
    footer_frame.pack(fill="x", side="bottom")
    footer_frame.pack_propagate(False)

    close_btn = tk.Button(
        footer_frame,
        text=get_text("return_to_game"),
        font=("Segoe UI", 16, "bold"),
        bg="#e74c3c", fg="white",
        activebackground="#c0392b", activeforeground="white",
        command=lambda: return_to_main_game(),
        cursor="hand2",
        relief="raised",
        bd=4,
        padx=30
    )
    close_btn.pack(pady=20)

def open_minigame3_window():
    global minigame3_cooldown_until
    now = int(time.time())
    if now < minigame3_cooldown_until:
        return

    # Hide main game interface
    for widget in root.winfo_children():
        widget.pack_forget()

    # Create full-screen minigame interface
    minigame_frame = tk.Frame(root, bg="#0a0a15")
    minigame_frame.pack(fill="both", expand=True)

    # Add gradient-like header
    header_frame = tk.Frame(minigame_frame, bg="#1a1a2e", height=100)
    header_frame.pack(fill="x", pady=(0, 30))
    header_frame.pack_propagate(False)

    title_label = tk.Label(
        header_frame,
        text=get_text("minigame3_title"),
        font=("Segoe UI", 32, "bold"),
        bg="#1a1a2e", fg="#ffd700"
    )
    title_label.pack(pady=30)

    # Main content frame with border
    content_frame = tk.Frame(minigame_frame, bg="#0f0f23", relief="raised", bd=3)
    content_frame.pack(fill="both", expand=True, padx=40, pady=(0, 30))

    instructions = tk.Label(
        content_frame,
        text=get_text("minigame3_instructions"),
        font=("Segoe UI", 14),
        bg="#0f0f23", fg="#ffd700",
        wraplength=700,
        justify="center"
    )
    instructions.pack(pady=30)

    score = [0]
    timer = [10]
    running = [False]
    countdown_job = [None]

    # Stats frame with decorative border
    stats_frame = tk.Frame(content_frame, bg="#2a2a3e", relief="sunken", bd=2)
    stats_frame.pack(pady=20, padx=40, fill="x")

    score_label = tk.Label(
        stats_frame, text=get_text("minigame3_score", 0),
        font=("Segoe UI", 20, "bold"),
        bg="#2a2a3e", fg="#ffd700"
    )
    score_label.pack(pady=15)

    timer_label = tk.Label(
        stats_frame, text=get_text("minigame3_time", 10),
        font=("Segoe UI", 16),
        bg="#2a2a3e", fg="#e74c3c"
    )
    timer_label.pack(pady=5)

    result_label = tk.Label(
        content_frame,
        text="",
        font=("Segoe UI", 14, "bold"),
        bg="#0f0f23", fg="#2ecc71"
    )
    result_label.pack(pady=20)

    def click_action():
        if running[0]:
            score[0] += 1
            score_label.config(text=get_text("minigame3_score", score[0]))

    # Enhanced click button
    click_btn = tk.Button(
        content_frame,
        text=get_text("minigame3_click_button"),
        font=("Segoe UI", 24, "bold"),
        bg="#ffd700", fg="black",
        activebackground="#ffed4e", activeforeground="black",
        width=15, height=4,
        command=click_action,
        cursor="hand2",
        state="disabled",
        relief="raised",
        bd=4
    )
    click_btn.pack(pady=30)

    def end_game():
        running[0] = False
        click_btn.config(state="disabled")
        if countdown_job[0]:
            root.after_cancel(countdown_job[0])
            countdown_job[0] = None
        # Ultimate reward: 1000000 coins per click!
        reward = score[0] * 1000000
        global currency, minigame3_cooldown_until
        currency += reward
        minigame3_cooldown_until = int(time.time()) + 600  # 10 minute cooldown
        update_all_displays()
        result_label.config(
            text=get_text("minigame3_result", score[0], reward),
            fg="#2ecc71",
            wraplength=700,
            justify="center"
        )
        save_game()
        def after_close():
            return_to_main_game()
        close_btn.config(command=after_close)

    def countdown():
        if not running[0]:
            return
        if timer[0] > 0:
            timer[0] -= 1
            timer_label.config(text=get_text("minigame3_time", timer[0]))
            countdown_job[0] = root.after(1000, countdown)
        else:
            end_game()

    def start_game():
        if countdown_job[0]:
            root.after_cancel(countdown_job[0])
            countdown_job[0] = None
        score[0] = 0
        timer[0] = 10
        running[0] = True
        score_label.config(text=get_text("minigame3_score", 0))
        timer_label.config(text=get_text("minigame3_time", 10))
        result_label.config(text="")
        click_btn.config(state="normal")
        countdown()

    start_game()

    # Footer frame
    footer_frame = tk.Frame(minigame_frame, bg="#0a0a15", height=80)
    footer_frame.pack(fill="x", side="bottom")
    footer_frame.pack_propagate(False)

    close_btn = tk.Button(
        footer_frame,
        text=get_text("return_to_game"),
        font=("Segoe UI", 16, "bold"),
        bg="#e74c3c", fg="white",
        activebackground="#c0392b", activeforeground="white",
        command=lambda: return_to_main_game(),
        cursor="hand2",
        relief="raised",
        bd=4,
        padx=30
    )
    close_btn.pack(pady=20)

def update_all_displays():
    if currency_label:
        currency_label.config(text=f"💰 {currency:,} {get_text('coins')}")
    if power_label:
        update_power_display()
    if total_clicks_label:
        total_clicks_label.config(text=f"🖱️ {get_text('total_clicks')}: {total_clicks:,}")
    # Update all upgrade buttons
    upgrade_configs = [
        ("more_clicks", get_text("more_clicks"), "#9b59b6"),
        ("lucky_fingers", get_text("lucky_fingers"), "#e67e22"),
        ("golden_touch", get_text("golden_touch"), "#f1c40f"),
        ("diamond_hands", get_text("diamond_hands"), "#3498db"),
        ("cosmic_power", get_text("cosmic_power"), "#8e44ad"),
        ("infinity_clicker", get_text("infinity_clicker"), "#e74c3c"),
        ("turbo_fingers", get_text("turbo_fingers"), "#ff6b6b"),
        ("lightning_reflexes", get_text("lightning_reflexes"), "#4ecdc4"),
        ("cyber_enhancement", get_text("cyber_enhancement"), "#45b7d1"),
        ("quantum_clicking", get_text("quantum_clicking"), "#96ceb4"),
        ("neural_interface", get_text("neural_interface"), "#ffeaa7"),
        ("bionic_arms", get_text("bionic_arms"), "#dda0dd"),
        ("time_manipulation", get_text("time_manipulation"), "#98d8c8"),
        ("reality_bender", get_text("reality_bender"), "#f7dc6f"),
        ("dimension_walker", get_text("dimension_walker"), "#bb8fce"),
        ("multiverse_tapper", get_text("multiverse_tapper"), "#85c1e9"),
        ("god_mode", get_text("god_mode"), "#f8c471"),
        ("universe_creator", get_text("universe_creator"), "#f1948a"),
        ("omnipotent_clicker", get_text("omnipotent_clicker"), "#c39bd3"),
        ("transcendent_being", get_text("transcendent_being"), "#7fb3d3"),
        ("abstract_entity", get_text("abstract_entity"), "#abebc6"),
        ("concept_manipulator", get_text("concept_manipulator"), "#f9e79f"),
        ("logic_defier", get_text("logic_defier"), "#f5b7b1"),
        ("mathematics_breaker", get_text("mathematics_breaker"), "#d7bde2"),
        ("infinity_surpasser", get_text("infinity_surpasser"), "#a9cce3"),
        ("beyond_comprehension", get_text("beyond_comprehension"), "#a3e4d7"),
        ("absolute_clicking", get_text("absolute_clicking"), "#fad7a0"),
        ("paradox_wielder", get_text("paradox_wielder"), "#edbb99"),
        ("singularity_master", get_text("singularity_master"), "#d5a6bd"),
        ("existence_controller", get_text("existence_controller"), "#a6acaf"),
        ("final_evolution", get_text("final_evolution"), "#ffd700")
    ]
    for upgrade_id, name, color in upgrade_configs:
        if upgrade_id in upgrade_buttons:
            upgrade_data = upgrades[upgrade_id]
            can_afford = currency >= upgrade_data['cost']
            button_text = f"{name}\nLevel: {upgrade_data['level']}\nCost: {upgrade_data['cost']:,}\n+{upgrade_data['power']} per click"
            button_color = color if can_afford else "#2c3e50"
            upgrade_buttons[upgrade_id].config(
                text=button_text,
                bg=button_color,
                state="normal" if can_afford else "disabled",
                cursor="hand2" if can_afford else "arrow"
            )
    add_minigame_button()

def create_upgrade_button(parent, upgrade_id, name, color, description):
    upgrade_data = upgrades[upgrade_id]
    can_afford = currency >= upgrade_data['cost']
    button_color = color if can_afford else "#2c3e50"
    button_text = f"{name}\nLevel: {upgrade_data['level']}\nCost: {upgrade_data['cost']:,}\n+{upgrade_data['power']} per click"
    button = tk.Button(
        parent,
        text=button_text,
        font=("Segoe UI", 10, "bold"),
        bg=button_color, fg="white",
        activebackground=color, activeforeground="white",
        height=5, width=32,
        command=lambda: buy_upgrade(upgrade_id),
        cursor="hand2" if can_afford else "arrow",
        relief="flat",
        bd=2,
        wraplength=250,
        justify="center",
        state="normal" if can_afford else "disabled"
    )
    button.pack(pady=8, padx=15, fill="x")
    upgrade_buttons[upgrade_id] = button

def _on_mousewheel(event, canvas):
    canvas.yview_scroll(int(-1*(event.delta/120)), "units")

def _bind_to_mousewheel(canvas):
    def _on_enter(event):
        canvas.bind_all("<MouseWheel>", lambda e: _on_mousewheel(e, canvas))
    def _on_leave(event):
        canvas.unbind_all("<MouseWheel>")
    canvas.bind('<Enter>', _on_enter)
    canvas.bind('<Leave>', _on_leave)

def start_game():
    load_game()
    title_frame.pack_forget()
    create_main_interface()
    update_all_displays()

def add_minigame_button():
    global minigame_button, minigame2_button, minigame3_button

    print(f"Debug: add_minigame_button called. game_frame={game_frame}, main_frame={main_frame}")

    # Clear existing buttons
    for button in [minigame_button, minigame2_button, minigame3_button]:
        if button:
            button.place_forget()
            button.destroy()
    minigame_button = minigame2_button = minigame3_button = None

    if not game_frame or not main_frame:
        print("Debug: game_frame or main_frame not available")
        return

    # Count how many minigames are unlocked
    unlocked_games = []
    if minigame_unlocked:
        unlocked_games.append(1)
    if minigame2_unlocked:
        unlocked_games.append(2)
    if minigame3_unlocked:
        unlocked_games.append(3)

    if not unlocked_games:
        return

    now = int(time.time())
    main_frame.update_idletasks()
    frame_height = main_frame.winfo_height()

    # Calculate button positions based on number of unlocked games
    num_games = len(unlocked_games)
    button_width = 180
    total_width = num_games * button_width + (num_games - 1) * 20  # 20px spacing
    start_x = (main_frame.winfo_width() - total_width) // 2

    button_y = frame_height - 150 if frame_height > 300 else int(frame_height * 0.85)

    button_index = 0

    # Minigame 1
    if minigame_unlocked:
        cooldown_left = max(0, minigame_cooldown_until - now)
        if cooldown_left > 0:
            mins, secs = divmod(cooldown_left, 60)
            text = f"🎮 {get_text('cooldown')}\n{mins:02d}:{secs:02d}"
            bg_color = "#7f8c8d"
            command = None
            state = "disabled"
        else:
            text = get_text("minigame1_button")
            bg_color = "#27ae60"
            command = open_minigame_window
            state = "normal"

        minigame_button = tk.Button(
            main_frame,
            text=text,
            font=("Segoe UI", 12, "bold"),
            bg=bg_color, fg="white",
            activebackground="#219150", activeforeground="white",
            command=command,
            cursor="hand2" if state == "normal" else "arrow",
            relief="raised",
            bd=3,
            state=state,
            width=18
        )
        button_x = start_x + button_index * (button_width + 20)
        minigame_button.place(x=button_x, y=button_y, anchor="nw")
        minigame_button.lift()
        button_index += 1

    # Minigame 2
    if minigame2_unlocked:
        cooldown_left = max(0, minigame2_cooldown_until - now)
        if cooldown_left > 0:
            mins, secs = divmod(cooldown_left, 60)
            text = f"🎯 {get_text('cooldown')}\n{mins:02d}:{secs:02d}"
            bg_color = "#7f8c8d"
            command = None
            state = "disabled"
        else:
            text = get_text("minigame2_button")
            bg_color = "#ff6b6b"
            command = open_minigame2_window
            state = "normal"

        minigame2_button = tk.Button(
            main_frame,
            text=text,
            font=("Segoe UI", 12, "bold"),
            bg=bg_color, fg="white",
            activebackground="#e55656", activeforeground="white",
            command=command,
            cursor="hand2" if state == "normal" else "arrow",
            relief="raised",
            bd=3,
            state=state,
            width=18
        )
        button_x = start_x + button_index * (button_width + 20)
        minigame2_button.place(x=button_x, y=button_y, anchor="nw")
        minigame2_button.lift()
        button_index += 1

    # Minigame 3
    if minigame3_unlocked:
        cooldown_left = max(0, minigame3_cooldown_until - now)
        if cooldown_left > 0:
            mins, secs = divmod(cooldown_left, 60)
            text = f"⚡ {get_text('cooldown')}\n{mins:02d}:{secs:02d}"
            bg_color = "#7f8c8d"
            command = None
            state = "disabled"
        else:
            text = get_text("minigame3_button")
            bg_color = "#ffd700"
            command = open_minigame3_window
            state = "normal"

        minigame3_button = tk.Button(
            main_frame,
            text=text,
            font=("Segoe UI", 12, "bold"),
            bg=bg_color, fg="black" if bg_color == "#ffd700" else "white",
            activebackground="#ffed4e", activeforeground="black",
            command=command,
            cursor="hand2" if state == "normal" else "arrow",
            relief="raised",
            bd=3,
            state=state,
            width=18
        )
        button_x = start_x + button_index * (button_width + 20)
        minigame3_button.place(x=button_x, y=button_y, anchor="nw")
        minigame3_button.lift()

    # Schedule cooldown updates only if needed
    def update_cooldowns():
        now_update = int(time.time())
        needs_update = False

        # Check if any button needs text update (cooldown changed)
        if minigame_button and minigame_unlocked:
            cooldown_left = max(0, minigame_cooldown_until - now_update)
            if cooldown_left > 0:
                mins, secs = divmod(cooldown_left, 60)
                expected_text = f"🎮 {get_text('cooldown')}\n{mins:02d}:{secs:02d}"
                if minigame_button.cget("text") != expected_text:
                    minigame_button.config(text=expected_text)
                needs_update = True
            elif minigame_button.cget("state") == "disabled":
                needs_update = True

        if minigame2_button and minigame2_unlocked:
            cooldown_left = max(0, minigame2_cooldown_until - now_update)
            if cooldown_left > 0:
                mins, secs = divmod(cooldown_left, 60)
                expected_text = f"🎯 {get_text('cooldown')}\n{mins:02d}:{secs:02d}"
                if minigame2_button.cget("text") != expected_text:
                    minigame2_button.config(text=expected_text)
                needs_update = True
            elif minigame2_button.cget("state") == "disabled":
                needs_update = True

        if minigame3_button and minigame3_unlocked:
            cooldown_left = max(0, minigame3_cooldown_until - now_update)
            if cooldown_left > 0:
                mins, secs = divmod(cooldown_left, 60)
                expected_text = f"⚡ {get_text('cooldown')}\n{mins:02d}:{secs:02d}"
                if minigame3_button.cget("text") != expected_text:
                    minigame3_button.config(text=expected_text)
                needs_update = True
            elif minigame3_button.cget("state") == "disabled":
                needs_update = True

        # Only refresh buttons if cooldowns expired
        if needs_update and ((minigame_unlocked and minigame_cooldown_until <= now_update and minigame_button and minigame_button.cget("state") == "disabled") or
                            (minigame2_unlocked and minigame2_cooldown_until <= now_update and minigame2_button and minigame2_button.cget("state") == "disabled") or
                            (minigame3_unlocked and minigame3_cooldown_until <= now_update and minigame3_button and minigame3_button.cget("state") == "disabled")):
            add_minigame_button()
        elif needs_update:
            root.after(1000, update_cooldowns)

    # Check if any cooldowns are active and schedule next update
    if (minigame_unlocked and minigame_cooldown_until > now) or \
       (minigame2_unlocked and minigame2_cooldown_until > now) or \
       (minigame3_unlocked and minigame3_cooldown_until > now):
        root.after(1000, update_cooldowns)

# Floating text strictly over the coin button area
# This confines the visual effect to the coin and avoids overlapping other UI like minigame buttons

def show_floating_text_over_coin(text):
    try:
        if not main_frame or not coin_button:
            return
        # Ensure geometry is up to date
        main_frame.update_idletasks()
        coin_button.update_idletasks()

        # Colors consistent with existing effect
        colors = ["#2ecc71", "#3498db", "#e74c3c", "#f39c12", "#9b59b6", "#1abc9c"]
        color = random.choice(colors)

        # Compute coin center in main_frame coordinates
        coin_cx = coin_button.winfo_rootx() - main_frame.winfo_rootx() + coin_button.winfo_width() // 2
        coin_cy = coin_button.winfo_rooty() - main_frame.winfo_rooty() + coin_button.winfo_height() // 2

        # Start near the top of the coin with a small random horizontal jitter within the coin bounds
        jitter_x = int(max(6, coin_button.winfo_width() * 0.2))
        start_x = coin_cx + random.randint(-jitter_x, jitter_x)
        start_y = coin_cy - int(coin_button.winfo_height() * 0.3)

        floating_label = tk.Label(
            main_frame,
            text=text,
            font=("Segoe UI", 14, "bold"),
            fg=color,
            bg=main_frame.cget("bg"),
        )

        # Animate upward and fade slightly by alternating bold/normal weight to mimic fade
        total_steps = 30
        rise_per_step = 3

        def animate(step=0, y=start_y):
            if step == 0:
                floating_label.place(x=start_x, y=y, anchor="center")
            if step >= total_steps:
                try:
                    floating_label.destroy()
                except Exception:
                    pass
                return
            try:
                # Slight style toggle to simulate fading without alpha
                if step % 2 == 0:
                    floating_label.config(font=("Segoe UI", 13))
                else:
                    floating_label.config(font=("Segoe UI", 14, "bold"))
                floating_label.place(x=start_x, y=y - rise_per_step * step, anchor="center")
            except Exception:
                return
            root.after(16, lambda: animate(step + 1, y))  # ~60 FPS

        animate()
    except Exception:
        # Never let a visual effect break gameplay
        pass


def click_item_with_effects():
    global currency, total_clicks
    effective_power = get_effective_click_power()
    currency += effective_power
    total_clicks += 1
    update_all_displays()
    if total_clicks % 10 == 0:
        save_game()
    try:
        coin_button.config(relief="sunken")
        root.after(50, lambda: coin_button.config(relief="flat"))
    except:
        pass
    show_floating_text_over_coin(f"+{effective_power}")

def show_floating_text(text):
    if not main_frame or not coin_button:
        print(f"Debug: main_frame={main_frame}, coin_button={coin_button}")
        return
    colors = ["#2ecc71", "#3498db", "#e74c3c", "#f39c12", "#9b59b6", "#1abc9c"]
    color = random.choice(colors)
    coin_button.update_idletasks()
    floating_label = tk.Label(
        main_frame,
        text=text,
        font=("Segoe UI", 18, "bold"),
        fg=color,
        bg="#1a1a2e",
        bd=0,
        highlightthickness=0
    )
    horizontal_spread = 80
    vertical_start = -120
    x_offset_px = random.uniform(-horizontal_spread, horizontal_spread)
    y_offset_px = vertical_start + random.uniform(-20, 20)
    main_frame.update_idletasks()
    frame_width = main_frame.winfo_width()
    frame_height = main_frame.winfo_height()
    if frame_width > 0 and frame_height > 0:
        x_offset_rel = x_offset_px / frame_width
        y_offset_rel = y_offset_px / frame_height
        start_x = 0.5 + x_offset_rel
        start_y = 0.5 + y_offset_rel
    else:
        start_x = 0.5 + random.uniform(-0.1, 0.1)
        start_y = 0.3
    start_x = max(0.1, min(0.9, start_x))
    start_y = max(0.05, min(0.4, start_y))
    floating_label.place(
        relx=start_x,
        rely=start_y,
        anchor="center"
    )
    def animate_float(step=0):
        if step < 40:
            progress = step / 40.0
            current_y = start_y - (progress * 0.15)
            try:
                floating_label.place(relx=start_x, rely=current_y, anchor="center")
                if step > 20:
                    fade_progress = (step - 20) / 20.0
                    if fade_progress > 0.5:
                        faded_color = "#666666"
                        floating_label.config(fg=faded_color)
                root.after(50, lambda: animate_float(step + 1))
            except tk.TclError:
                return
        else:
            try:
                floating_label.destroy()
            except tk.TclError:
                pass
    animate_float()

def show_upgrade_success_beside_button(upgrade_id):
    # Get cursor position relative to the root window
    cursor_x = root.winfo_pointerx() - root.winfo_rootx()
    cursor_y = root.winfo_pointery() - root.winfo_rooty()

    success_label = tk.Label(
        root, text="✅ Upgrade Purchased!",
        font=("Segoe UI", 14, "bold"),
        bg="#2ecc71",
        fg="white",
        bd=3,
        relief="raised",
        padx=12,
        pady=6
    )

    # Position the message near the cursor, 20px to the left to avoid covering it
    success_label.place(
        x=cursor_x - 20,
        y=cursor_y - 30,
        anchor="ne"
    )

    # Make sure the message stays within window bounds
    root.update_idletasks()
    label_width = success_label.winfo_reqwidth()
    label_height = success_label.winfo_reqheight()
    window_width = root.winfo_width()
    window_height = root.winfo_height()

    # Adjust position if it goes outside window bounds
    final_x = max(cursor_x - 20, label_width + 10)
    final_y = max(cursor_y - 30, 10)
    final_y = min(final_y, window_height - label_height - 10)

    success_label.place(x=final_x, y=final_y, anchor="ne")

    # Auto-remove after 2 seconds with fade effect
    def fade_out(alpha=1.0):
        if alpha > 0:
            # Simple fade by changing color intensity
            fade_step = alpha - 0.1
            if fade_step <= 0:
                try:
                    success_label.destroy()
                except:
                    pass
            else:
                root.after(100, lambda: fade_out(fade_step))
        else:
            try:
                success_label.destroy()
            except:
                pass

    root.after(1500, lambda: fade_out())

def show_insufficient_funds_beside_button(upgrade_id):
    # Get cursor position relative to the root window
    cursor_x = root.winfo_pointerx() - root.winfo_rootx()
    cursor_y = root.winfo_pointery() - root.winfo_rooty()

    error_label = tk.Label(
        root, text="❌ Not enough coins!",
        font=("Segoe UI", 14, "bold"),
        bg="#e74c3c",
        fg="white",
        bd=3,
        relief="raised",
        padx=12,
        pady=6
    )

    # Position the message near the cursor, 20px to the left to avoid covering it
    error_label.place(
        x=cursor_x - 20,
        y=cursor_y - 30,
        anchor="ne"
    )

    # Make sure the message stays within window bounds
    root.update_idletasks()
    label_width = error_label.winfo_reqwidth()
    label_height = error_label.winfo_reqheight()
    window_width = root.winfo_width()
    window_height = root.winfo_height()

    # Adjust position if it goes outside window bounds
    final_x = max(cursor_x - 20, label_width + 10)
    final_y = max(cursor_y - 30, 10)
    final_y = min(final_y, window_height - label_height - 10)

    error_label.place(x=final_x, y=final_y, anchor="ne")

    # Auto-remove after 1.5 seconds
    root.after(1500, error_label.destroy)

def on_closing():
    save_game()
    root.destroy()

def exit_fullscreen(event):
    root.attributes('-fullscreen', False)

def open_cheat_menu(event=None):
    cheat_win = tk.Toplevel(root)
    cheat_win.title("💸 Developer Cheat Menu")
    cheat_win.geometry("350x200")
    cheat_win.configure(bg="#222831")
    cheat_win.resizable(False, False)
    cheat_win.transient(root)
    cheat_win.grab_set()
    label = tk.Label(
        cheat_win,
        text="Give yourself coins (DEV TOOL)\n\n!!! REMOVE BEFORE PUBLISHING !!!",
        font=("Segoe UI", 12, "bold"),
        bg="#222831", fg="#f1c40f"
    )
    label.pack(pady=(15, 10))
    entry_var = tk.StringVar()
    entry = tk.Entry(
        cheat_win,
        textvariable=entry_var,
        font=("Consolas", 16),
        justify="center"
    )
    entry.pack(pady=10)
    entry.focus_set()
    def grant_coins():
        global currency
        try:
            amount = int(entry_var.get())
            if amount < 0:
                raise ValueError
            currency += amount
            update_all_displays()
            save_game()
            result = tk.Label(
                cheat_win,
                text=f"Added {amount:,} coins!",
                font=("Segoe UI", 12, "bold"),
                bg="#222831", fg="#2ecc71"
            )
            result.pack(pady=5)
        except Exception:
            result = tk.Label(
                cheat_win,
                text="Invalid amount!",
                font=("Segoe UI", 12, "bold"),
                bg="#222831", fg="#e74c3c"
            )
            result.pack(pady=5)
    grant_btn = tk.Button(
        cheat_win,
        text="Grant Coins",
        font=("Segoe UI", 14, "bold"),
        bg="#27ae60", fg="white",
        activebackground="#219150", activeforeground="white",
        command=grant_coins,
        cursor="hand2"
    )
    grant_btn.pack(pady=5)
    close_btn = tk.Button(
        cheat_win,
        text="Close",
        font=("Segoe UI", 12),
        bg="#e74c3c", fg="white",
        command=cheat_win.destroy,
        cursor="hand2"
    )
    close_btn.pack(pady=10)

def bind_cheat_menu():
    root.bind("<F12>", open_cheat_menu)

# Setup main window
root = tk.Tk()
coin_photo = None
try:
    coin_img_path = os.path.join(os.path.dirname(__file__), "coin.png")
    if os.path.exists(coin_img_path):
        coin_img = Image.open(coin_img_path)
        coin_img = coin_img.resize((140, 140), Image.ANTIALIAS)
        coin_photo = ImageTk.PhotoImage(coin_img)
except Exception as e:
    print(f"Error loading coin image: {e}")
    coin_photo = None

root.title("💰 Ultimate Clicker Empire")
root.attributes('-fullscreen', True)
root.bind("<Escape>", exit_fullscreen)
root.configure(bg="#0c0c0c")
root.protocol("WM_DELETE_WINDOW", on_closing)

title_frame = tk.Frame(root, bg="#0c0c0c")
title_frame.pack(fill="both", expand=True)
canvas = tk.Canvas(title_frame, bg="#0c0c0c", highlightthickness=0)
canvas.pack(fill="both", expand=True)
# Store references for language updates
title_label = tk.Label(
    title_frame, text=get_text("title"),
    font=("Segoe UI", 56, "bold"),
    bg="#0c0c0c", fg="#f39c12"
)
title_label.place(relx=0.5, rely=0.3, anchor="center")
subtitle_label = tk.Label(
    title_frame, text=get_text("subtitle"),
    font=("Segoe UI", 20),
    bg="#0c0c0c", fg="#bdc3c7"
)
subtitle_label.place(relx=0.5, rely=0.45, anchor="center")
play_button = tk.Button(
    title_frame, text=get_text("start_button"), font=("Segoe UI", 24, "bold"),
    bg="#e74c3c", fg="white",
    activebackground="#c0392b", activeforeground="white",
    padx=40, pady=20,
    command=start_game,
    cursor="hand2",
    relief="flat",
    bd=0
)
play_button.place(relx=0.5, rely=0.65, anchor="center")
instructions = tk.Label(
    title_frame, text=get_text("exit_instruction"),
    font=("Segoe UI", 12),
    bg="#0c0c0c", fg="#7f8c8d"
)
instructions.place(relx=0.5, rely=0.85, anchor="center")

# Add flag buttons to main menu
create_main_menu_flags(title_frame)
create_menu_button(root)

# Bind F12 for cheat menu (DEV ONLY)
bind_cheat_menu()

# Auto clicker cleanup on exit
def cleanup_on_exit():
    stop_auto_clicker_system()
    save_game()

atexit.register(cleanup_on_exit)

# Initialize multiplier system
calculate_total_multiplier()

# Start auto clicker system if needed when game loads
def check_and_start_auto_clickers():
    has_active_clickers = any(clicker['owned'] and clicker['active'] for clicker in auto_clickers.values())
    if has_active_clickers:
        start_auto_clicker_system()

# Schedule auto clicker check after the game starts
root.after(1000, check_and_start_auto_clickers)

try:
    root.mainloop()
finally:
    cleanup_on_exit()
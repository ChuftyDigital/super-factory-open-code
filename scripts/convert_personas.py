#!/usr/bin/env python3
"""
Character Persona Converter - Working Version
Converts text-based character profiles to JSON format for ComfyUI workflow
"""

import json
import re
import os
from pathlib import Path
from typing import Dict, List, Optional


class PersonaConverter:
    """Converts text personas to structured JSON"""

    def __init__(self, characters_dir: str):
        self.characters_dir = Path(characters_dir)
        self.output_dir = Path("input/personas")
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def parse_guide_file(self, guide_file) -> Dict:
        """Parse the AI_MODEL_PERSONAS_CHARACTER_GUIDE.txt file"""
        with open(guide_file, "r", encoding="utf-8") as f:
            content = f.read()

        characters = {}

        # Pattern to find character headers
        header_pattern = r"###\s+(\d+)\.\s+([^\n]+?)\s+-\s+([^\n]+)"
        headers = list(re.finditer(header_pattern, content))

        print(f"  Found {len(headers)} characters in guide file")

        for i, header_match in enumerate(headers):
            num = header_match.group(1)
            name = header_match.group(2).strip()
            niche_header = header_match.group(3).strip()

            # Get the position of this match
            start_pos = header_match.end()

            # Get position of next character or end of file
            if i < len(headers) - 1:
                end_pos = headers[i + 1].start()
            else:
                end_pos = len(content)

            # Extract this character's section
            char_section = content[start_pos:end_pos]

            # Parse details from section
            location_match = re.search(
                r"\*\*Location:\*\*\s*([^|]+?)\s*\|\s*\*\*Age:\*\*\s*(\d+)",
                char_section,
            )
            niche_match = re.search(r"\*\*Niche:\*\*\s*([^\n]+)", char_section)
            price_match = re.search(r"\*\*Price:\*\*\s*([^\n|]+)", char_section)
            earnings_match = re.search(r"\*\*Earnings:\*\*\s*([^\n]+)", char_section)
            character_match = re.search(r"\*\*Character:\*\*\s*([^\n]+)", char_section)
            appeal_match = re.search(r"\*\*Key Appeal:\*\*\s*([^\n]+)", char_section)

            if location_match and niche_match:
                location = location_match.group(1).strip()
                age = location_match.group(2).strip()
                niche_desc = niche_match.group(1).strip()
                price = price_match.group(1).strip() if price_match else "N/A"
                earnings = earnings_match.group(1).strip() if earnings_match else "N/A"
                character = character_match.group(1).strip() if character_match else ""
                appeal = appeal_match.group(1).strip() if appeal_match else ""

                # Clean name for filename
                name_clean = name.replace(" ", "_").replace("-", "_")

                characters[name_clean] = {
                    "character_id": f"char_{num.zfill(3)}",
                    "name": name,
                    "age": int(age),
                    "location": location,
                    "niche": niche_desc,
                    "price": price,
                    "earnings": earnings,
                    "character_summary": character,
                    "key_appeal": appeal,
                    "number": int(num),
                }

        return characters

    def determine_ethnicity_nationality(self, name: str, character: str) -> tuple:
        """Infer ethnicity and nationality from name and character description"""
        name_lower = name.lower()
        char_lower = character.lower()

        # Nationality patterns
        nationality_map = {
            "colombian": ("Latina", "Colombian"),
            "mexican": ("Latina", "Mexican"),
            "brazilian": ("Latina", "Brazilian"),
            "english": ("European", "British"),
            "british": ("European", "British"),
            "italian": ("European", "Italian"),
            "russian": ("European", "Russian"),
            "ukrainian": ("European", "Ukrainian"),
            "canadian": ("North American", "Canadian"),
            "japanese": ("Asian", "Japanese"),
            "french": ("European", "French"),
            "texas": ("North American", "American"),
            "indian": ("South Asian", "Indian"),
            "scottish": ("European", "Scottish"),
            "australian": ("Oceanian", "Australian"),
            "american": ("North American", "American"),
            "german": ("European", "German"),
            "portland": ("North American", "American"),
            "san francisco": ("North American", "American"),
            "los angeles": ("North American", "American"),
            "miami": ("North American", "American"),
            "atlanta": ("North American", "American"),
            "san diego": ("North American", "American"),
            "berlin": ("European", "German"),
            "edinburgh": ("European", "Scottish"),
            "nashville": ("North American", "American"),
            "austin": ("North American", "American"),
            "gold coast": ("Oceanian", "Australian"),
            "milan": ("European", "Italian"),
            "paris": ("European", "French"),
            "tokyo": ("Asian", "Japanese"),
            "osaka": ("Asian", "Japanese"),
            "bali": ("South Asian", "Indonesian"),
            "mumbai": ("South Asian", "Indian"),
            "orange county": ("North American", "American"),
            "rio de janeiro": ("Latina", "Brazilian"),
            "mexico city": ("Latina", "Mexican"),
        }

        for key, (ethnicity, nationality) in nationality_map.items():
            if key in char_lower or key in name_lower:
                return ethnicity, nationality

        return ("Mixed", "American")  # Default

    def infer_physical_traits(self, character: str, key_appeal: str) -> Dict:
        """Infer physical traits from character description"""
        char_lower = character.lower()
        appeal_lower = key_appeal.lower()

        traits = {
            "body_type": "Slim with feminine curves",
            "skin_tone": "Natural",
            "hair": {"color": "Dark brown", "length": "Long", "texture": "Straight"},
            "eyes": {"color": "Brown", "shape": "Almond"},
            "distinctive_features": "",
        }

        # Body type patterns
        if "curvy" in appeal_lower or "curves" in appeal_lower:
            traits["body_type"] = "Curvy with hourglass figure"
        elif "athletic" in char_lower or "fitness" in char_lower:
            traits["body_type"] = "Athletic and toned"
        elif "petite" in char_lower or "petite" in appeal_lower:
            traits["body_type"] = "Petite and slender"
        elif "bbw" in char_lower.lower():
            traits["body_type"] = "Full-figured with soft curves"

        # Skin tone patterns
        if (
            "latina" in appeal_lower
            or "brazilian" in char_lower
            or "mexican" in char_lower
        ):
            traits["skin_tone"] = "Warm olive"
        elif "black" in appeal_lower or "melanin" in appeal_lower:
            traits["skin_tone"] = "Deep melanin-rich"
        elif "asian" in appeal_lower:
            traits["skin_tone"] = "Porcelain to light olive"
        elif "japanese" in char_lower:
            traits["skin_tone"] = "Porcelain with warm undertones"
        elif "scottish" in char_lower or "irish" in char_lower:
            traits["skin_tone"] = "Fair with freckles"

        # Hair patterns
        if "blonde" in char_lower:
            traits["hair"]["color"] = "Blonde"
        elif "brunette" in char_lower or "dark hair" in char_lower:
            traits["hair"]["color"] = "Dark brown"
        elif "redhead" in char_lower or "red hair" in char_lower:
            traits["hair"]["color"] = "Auburn red"
        elif "black hair" in char_lower:
            traits["hair"]["color"] = "Black"
        elif "platinum" in char_lower:
            traits["hair"]["color"] = "Platinum blonde"

        # Eye patterns
        if "blue eyes" in char_lower:
            traits["eyes"]["color"] = "Blue"
        elif "green eyes" in char_lower:
            traits["eyes"]["color"] = "Green"
        elif "hazel" in char_lower:
            traits["eyes"]["color"] = "Hazel"
        elif "grey eyes" in char_lower or "gray eyes" in char_lower:
            traits["eyes"]["color"] = "Grey"

        # Distinctive features
        features = []
        if "tattoo" in char_lower:
            features.append("Full sleeve tattoos")
        if "piercing" in char_lower:
            features.append("Facial piercings")
        if "freckles" in char_lower:
            features.append("Natural freckles")
        if "dimples" in char_lower:
            features.append("Dimples when smiling")

        traits["distinctive_features"] = (
            ", ".join(features) if features else "Unique natural beauty"
        )

        return traits

    def determine_content_lanes(self, character: str, niche: str) -> Dict:
        """Determine content lane preferences"""
        char_lower = character.lower()
        niche_lower = niche.lower()

        lanes = {
            "sfw": ["lifestyle", "fashion", "travel"],
            "suggestive": ["glamour", "implied"],
            "spicy": ["intimate", "lingerie"],
            "nsfw": ["explicit", "adult"],
        }

        # Adjust based on niche
        if "bikini" in niche_lower or "beach" in niche_lower:
            lanes["sfw"] = ["beach lifestyle", "swimwear fashion", "fitness"]
            lanes["suggestive"] = ["beach glamour", "swimwear modeling", "sun-kissed"]
        elif "cosplay" in niche_lower or "anime" in niche_lower:
            lanes["sfw"] = ["cosplay", "anime", "costume design"]
            lanes["suggestive"] = ["character portraits", "anime aesthetic"]
        elif "fitness" in niche_lower or "athletic" in niche_lower:
            lanes["sfw"] = ["fitness", "workouts", "athletic lifestyle"]
            lanes["suggestive"] = ["fitness modeling", "gym glamour"]
        elif "gaming" in niche_lower:
            lanes["sfw"] = ["gaming", "streaming", "tech"]
            lanes["suggestive"] = ["gamer girl aesthetic", "streaming setup"]
        elif "fashion" in niche_lower or "couture" in niche_lower:
            lanes["sfw"] = ["high fashion", "runway", "designer"]
            lanes["suggestive"] = ["editorial", "fashion nude implied"]
        elif "college" in niche_lower or "girl next door" in niche_lower:
            lanes["sfw"] = ["college life", "student lifestyle", "casual"]
            lanes["suggestive"] = ["girlfriend experience", "playful", "innocent"]
        elif "dominatrix" in niche_lower or "bdsm" in niche_lower:
            lanes["spicy"] = ["domination", "power dynamics", "fetish"]
            lanes["nsfw"] = ["explicit BDSM", "domination scenes"]
        elif "milf" in niche_lower or "cougar" in niche_lower:
            lanes["sfw"] = ["mature lifestyle", "sophisticated fashion"]
            lanes["suggestive"] = ["mature glamour", "confident sensuality"]
        elif "alt" in niche_lower or "tattoo" in niche_lower:
            lanes["sfw"] = ["tattoo art", "alternative fashion", "punk aesthetic"]
            lanes["suggestive"] = ["tattoo reveals", "alternative glamour"]
            lanes["spicy"] = ["inked intimacy", "alternative nude"]

        return lanes

    def create_persona_json(self, char_data: Dict) -> Dict:
        """Create complete persona JSON structure"""

        ethnicity, nationality = self.determine_ethnicity_nationality(
            char_data["name"], char_data["character_summary"]
        )

        physical = self.infer_physical_traits(
            char_data["character_summary"], char_data["key_appeal"]
        )

        lanes = self.determine_content_lanes(
            char_data["character_summary"], char_data["niche"]
        )

        # Generate locations based on character
        locations = self.generate_locations(char_data["location"], char_data["niche"])

        # Generate wardrobe based on niche
        wardrobe = self.generate_wardrobe(char_data["niche"])

        # Generate style persona based on niche
        style_persona = self.generate_style_persona(char_data["niche"])

        persona = {
            "character_id": char_data["character_id"],
            "name": char_data["name"],
            "age": char_data["age"],
            "ethnicity": ethnicity,
            "nationality": nationality,
            "location": char_data["location"],
            "niche": char_data["niche"],
            "business_tier": char_data["price"],
            "physical_description": {
                "height": "5'6\"",
                "body_type": physical["body_type"],
                "skin_tone": physical["skin_tone"],
                "hair": physical["hair"],
                "eyes": physical["eyes"],
                "face_shape": "Oval with defined features",
                "distinctive_features": physical["distinctive_features"],
                "build": physical["body_type"],
            },
            "style_persona": style_persona,
            "personality_summary": char_data["character_summary"],
            "key_appeal": char_data["key_appeal"],
            "content_strategy": {
                "primary_platforms": ["Instagram", "Twitter/X", "OnlyFans"],
                "content_pillars": [
                    "Lifestyle content",
                    "Behind-the-scenes",
                    "Subscriber engagement",
                    "Personal storytelling",
                ],
                "posting_frequency": "Daily",
            },
            "content_preferences": lanes,
            "locations": locations,
            "wardrobe": wardrobe,
            "reference_images": {
                "face_01": f"{char_data['character_id']}_face_01.png",
                "face_02": f"{char_data['character_id']}_face_02.png",
                "face_03": f"{char_data['character_id']}_face_03.png",
            },
            "base_prompts": {
                "core_description": f"Photorealistic portrait of {char_data['name']}, {char_data['age']}-year-old {ethnicity} woman from {char_data['location']}",
                "style_modifiers": "professional photography, 8k resolution, natural lighting, realistic skin texture",
                "quality_boosters": "shot on Sony A7R IV, 85mm f/1.8 lens, shallow depth of field, film grain",
            },
            "generation_notes": {
                "consistency_priorities": [
                    "Maintain exact facial features",
                    "Keep skin texture realistic",
                    "Preserve body proportions",
                    "Maintain hair color and style",
                    f"Reflect {ethnicity} heritage accurately",
                ],
                "quality_requirements": [
                    "Photorealistic skin texture",
                    "Natural lighting",
                    "Professional composition",
                    "No artificial plastic look",
                ],
                "avoid_list": [
                    "Generic AI smooth skin",
                    "Distorted facial features",
                    "Inconsistent eye color",
                    "Unnatural body proportions",
                    "Stereotypical or fetishized portrayals",
                ],
            },
            "tags": [
                char_data["niche"].lower().replace(" ", "_"),
                nationality.lower(),
                ethnicity.lower(),
                "model",
                "influencer",
            ],
            "created_date": "2025-02-06",
            "version": "1.0",
            "source_file": f"{char_data['name'].replace(' ', '_')}_COMPLETE.txt",
        }

        return persona

    def generate_locations(self, location: str, niche: str) -> List[str]:
        """Generate appropriate locations based on character"""
        base_locations = [
            "Modern apartment",
            "Bedroom with natural light",
            "Hotel room",
            "Photography studio",
        ]

        niche_lower = niche.lower()
        location_lower = location.lower()

        # Add niche-specific locations
        if "beach" in niche_lower or "bikini" in niche_lower:
            base_locations.extend(
                [
                    "Tropical beach",
                    "Poolside",
                    "Beachfront balcony",
                    "Coastal resort",
                    "Ocean view terrace",
                ]
            )
        elif "cosplay" in niche_lower or "anime" in niche_lower:
            base_locations.extend(
                [
                    "Anime convention backdrop",
                    "Japanese street scene",
                    "Cherry blossom park",
                    "Tokyo apartment",
                    "Manga cafe",
                ]
            )
        elif "fitness" in niche_lower or "athletic" in niche_lower:
            base_locations.extend(
                [
                    "Gym setting",
                    "Yoga studio",
                    "Outdoor training area",
                    "Sports facility",
                    "Rooftop workout space",
                ]
            )
        elif "gaming" in niche_lower:
            base_locations.extend(
                [
                    "Gaming room with RGB lighting",
                    "PC setup with multiple monitors",
                    "Cozy gaming corner",
                    "Streamer setup",
                    "Tech-filled bedroom",
                ]
            )
        elif "fashion" in niche_lower:
            base_locations.extend(
                [
                    "High-end hotel suite",
                    "Designer boutique",
                    "Parisian apartment",
                    "Fashion studio",
                    "Luxury penthouse",
                ]
            )
        elif "equestrian" in niche_lower:
            base_locations.extend(
                [
                    "Country estate",
                    "Horse stable",
                    "Riding arena",
                    "English countryside",
                    "Manor house",
                ]
            )
        elif "college" in niche_lower or "student" in niche_lower:
            base_locations.extend(
                [
                    "Dorm room",
                    "University library",
                    "Coffee shop",
                    "Student apartment",
                    "Campus setting",
                ]
            )
        elif "tattoo" in niche_lower or "alt" in niche_lower:
            base_locations.extend(
                [
                    "Tattoo studio",
                    "Alternative art space",
                    "Urban loft",
                    "Graffiti wall backdrop",
                    "Industrial setting",
                ]
            )

        # Add location-specific
        if "miami" in location_lower:
            base_locations.extend(["Miami Beach", "Art Deco district", "South Beach"])
        elif "paris" in location_lower:
            base_locations.extend(
                ["Parisian balcony", "Eiffel Tower view", "Cafe terrace"]
            )
        elif "tokyo" in location_lower:
            base_locations.extend(
                ["Shibuya backdrop", "Harajuku street", "Tokyo apartment"]
            )
        elif "london" in location_lower or "england" in location_lower:
            base_locations.extend(
                ["London townhouse", "English garden", "Cotswolds cottage"]
            )

        return base_locations[:12]  # Return top 12

    def generate_wardrobe(self, niche: str) -> List[str]:
        """Generate wardrobe based on niche"""
        niche_lower = niche.lower()

        base_wardrobe = [
            "Black silk slip dress",
            "White oversized button-down shirt",
            "High-waisted tailored trousers",
            "Minimalist jewelry",
        ]

        if "beach" in niche_lower or "bikini" in niche_lower:
            base_wardrobe.extend(
                [
                    "Designer bikini set",
                    "Sheer beach cover-up",
                    "High-cut swimsuit",
                    "Linen beach pants",
                    "Strappy sandals",
                ]
            )
        elif "cosplay" in niche_lower:
            base_wardrobe.extend(
                [
                    "Anime character costumes",
                    "School uniform cosplay",
                    "Fantasy character outfits",
                    "Cute maid costume",
                    "Traditional Japanese clothing",
                ]
            )
        elif "fitness" in niche_lower:
            base_wardrobe.extend(
                [
                    "Sports bra and leggings set",
                    "Athletic shorts",
                    "Tank top",
                    "Running shoes",
                    "Fitness tracker",
                ]
            )
        elif "gaming" in niche_lower:
            base_wardrobe.extend(
                [
                    "Oversized gaming jersey",
                    "Cozy hoodie",
                    "Leggings",
                    "Graphic t-shirt",
                    "Casual streetwear",
                ]
            )
        elif "fashion" in niche_lower or "couture" in niche_lower:
            base_wardrobe.extend(
                [
                    "Designer evening gown",
                    "Chanel-inspired suit",
                    "Luxury lingerie",
                    "High fashion editorial pieces",
                    "Statement accessories",
                ]
            )
        elif "equestrian" in niche_lower:
            base_wardrobe.extend(
                [
                    "Riding breeches",
                    "Tailored riding jacket",
                    "Equestrian boots",
                    "Cashmere sweater",
                    "Country estate attire",
                ]
            )
        elif "college" in niche_lower or "girl next door" in niche_lower:
            base_wardrobe.extend(
                [
                    "Cozy sweater",
                    "Denim shorts",
                    "Cute sundress",
                    "Casual tank top",
                    "Comfortable jeans",
                ]
            )
        elif "dominatrix" in niche_lower or "bdsm" in niche_lower:
            base_wardrobe.extend(
                [
                    "Leather harness",
                    "Latex bodysuit",
                    "Thigh-high boots",
                    "Fishnet stockings",
                    "Strappy lingerie",
                ]
            )
        elif "alt" in niche_lower or "tattoo" in niche_lower:
            base_wardrobe.extend(
                [
                    "Band t-shirt",
                    "Distressed denim",
                    "Leather jacket",
                    "Fishnet layers",
                    "Combat boots",
                ]
            )
        elif "yoga" in niche_lower or "spiritual" in niche_lower:
            base_wardrobe.extend(
                [
                    "Yoga leggings",
                    "Sports bra",
                    "Flowing bohemian dress",
                    "Meditation shawl",
                    "Natural fiber clothing",
                ]
            )

        return base_wardrobe[:12]  # Return top 12

    def generate_style_persona(self, niche: str) -> Dict:
        """Generate style persona based on niche"""
        niche_lower = niche.lower()

        personas = {
            "bikini": {
                "fashion_sense": "Beach-chic with luxury swimwear",
                "color_palette": "Ocean blues, coral, white, gold",
                "signature_looks": [
                    "Designer bikinis",
                    "Beach cover-ups",
                    "Resort wear",
                ],
                "aesthetic": "Sun-kissed luxury",
            },
            "cosplay": {
                "fashion_sense": "Anime-inspired with costume craftsmanship",
                "color_palette": "Pastels, bold anime colors, black and white",
                "signature_looks": [
                    "Character costumes",
                    "Kawaii accessories",
                    "Anime street style",
                ],
                "aesthetic": "Kawaii anime culture",
            },
            "fitness": {
                "fashion_sense": "Athleisure with performance focus",
                "color_palette": "Neon accents, black, grey, energizing colors",
                "signature_looks": [
                    "Matching workout sets",
                    "Compression gear",
                    "Athletic wear",
                ],
                "aesthetic": "Strong and empowered",
            },
            "gaming": {
                "fashion_sense": "Casual comfort with gamer culture",
                "color_palette": "RGB-inspired, black, graphic prints",
                "signature_looks": ["Gaming jerseys", "Cozy hoodies", "Streetwear"],
                "aesthetic": "Gamer girl next door",
            },
            "fashion": {
                "fashion_sense": "Haute couture and designer pieces",
                "color_palette": "Classic neutrals, luxury tones, seasonal colors",
                "signature_looks": [
                    "Designer gowns",
                    "Tailored suits",
                    "Editorial pieces",
                ],
                "aesthetic": "Effortless Parisian chic",
            },
            "equestrian": {
                "fashion_sense": "Classic English country elegance",
                "color_palette": "Earth tones, tweed, rich leather, cream",
                "signature_looks": [
                    "Riding attire",
                    "Tweed jackets",
                    "Equestrian boots",
                ],
                "aesthetic": "Aristocratic countryside",
            },
            "college": {
                "fashion_sense": "Casual cute on a student budget",
                "color_palette": "Casual neutrals, soft pastels, trendy colors",
                "signature_looks": ["Cozy sweaters", "Cute dresses", "Casual jeans"],
                "aesthetic": "Girl next door authenticity",
            },
            "dominatrix": {
                "fashion_sense": "Power dressing with fetish elements",
                "color_palette": "Black, red, leather, latex shine",
                "signature_looks": ["Latex bodysuits", "Harnesses", "Thigh-high boots"],
                "aesthetic": "Dominant and commanding",
            },
            "alt": {
                "fashion_sense": "Alternative with punk and metal influences",
                "color_palette": "Black, dark colors, band merch, metal accents",
                "signature_looks": [
                    "Band t-shirts",
                    "Leather jackets",
                    "Distressed denim",
                ],
                "aesthetic": "Raw alternative authenticity",
            },
            "yoga": {
                "fashion_sense": "Bohemian spiritual with natural elements",
                "color_palette": "Earth tones, whites, natural dyes, soft colors",
                "signature_looks": ["Flowing dresses", "Yoga wear", "Natural fabrics"],
                "aesthetic": "Spiritual and serene",
            },
        }

        # Match niche to persona
        for key, persona in personas.items():
            if key in niche_lower:
                return persona

        # Default
        return {
            "fashion_sense": "Modern chic with personal flair",
            "color_palette": "Versatile neutrals with statement colors",
            "signature_looks": ["Classic pieces", "Trendy items", "Personal style"],
            "aesthetic": "Contemporary and confident",
        }

    def convert_all_characters(self):
        """Convert all characters from guide file"""
        guide_file = self.characters_dir / "AI_MODEL_PERSONAS_CHARACTER_GUIDE.txt"

        if not guide_file.exists():
            print(f"ERROR: Guide file not found: {guide_file}")
            return

        print(f"Reading guide file: {guide_file}")
        characters = self.parse_guide_file(guide_file)

        print(f"\nFound {len(characters)} characters")
        print("=" * 60)

        success_count = 0

        for name_clean, char_data in characters.items():
            try:
                # Create persona JSON
                persona = self.create_persona_json(char_data)

                # Save to file
                output_file = (
                    self.output_dir / f"{persona['character_id']}_{name_clean}.json"
                )
                with open(output_file, "w", encoding="utf-8") as f:
                    json.dump(persona, f, indent=2, ensure_ascii=False)

                print(f"[OK] {persona['name']} -> {output_file.name}")
                success_count += 1

            except Exception as e:
                print(f"[ERROR] {char_data.get('name', name_clean)}: {e}")

        print("=" * 60)
        print(f"\nSuccessfully converted {success_count}/{len(characters)} characters")
        print(f"Output directory: {self.output_dir.absolute()}")


def main():
    converter = PersonaConverter("characters")
    converter.convert_all_characters()

    print("\nNext Steps:")
    print("   1. Review generated JSON files in input/personas/")
    print("   2. Add detailed physical descriptions")
    print("   3. Prepare reference images (3 per character)")
    print("   4. Run batch generation script")


if __name__ == "__main__":
    main()

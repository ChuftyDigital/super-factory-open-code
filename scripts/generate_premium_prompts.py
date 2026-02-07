#!/usr/bin/env python3
"""
Premium FLUX Prompt Generator - Maximum Quality & Detail
Creates cinema-grade prompts optimized for FLUX.1 with exceptional photorealism
"""

import json
from pathlib import Path
from typing import Dict, List


class PremiumFluxPromptGenerator:
    def __init__(self):
        # Support both Windows and Linux paths
        self.base_dir = Path(__file__).parent.parent
        self.personas_dir = self.base_dir / "input" / "personas"
        self.output_dir = self.base_dir / "input"
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def load_personas(self) -> List[Dict]:
        personas = []
        for json_file in sorted(self.personas_dir.glob("char_*.json")):
            try:
                with open(json_file, "r", encoding="utf-8") as f:
                    personas.append(json.load(f))
            except Exception as e:
                print(f"Error loading {json_file}: {e}")
        return personas

    def get_detailed_physical_description(self, persona: Dict) -> str:
        """Extract and enhance physical description with rich detail"""
        physical = persona.get("physical_description", {})

        # Build comprehensive physical description
        parts = []

        # Height and build
        height = physical.get("height", "5'6\"")
        body_type = physical.get("body_type", "average build")
        build = physical.get("build", body_type)
        parts.append(f"She stands {height} tall with a {build}")

        # Hair description with rich detail
        hair = physical.get("hair", {})
        hair_color = hair.get("color", "brown")
        hair_length = hair.get("length", "medium")
        hair_texture = hair.get("texture", "straight")

        hair_descriptions = {
            "Long": f"cascading down past her shoulders, flowing naturally with subtle movement",
            "Medium": f"flowing gracefully around her shoulders with soft, natural movement",
            "Short": f"styled elegantly, framing her face with modern sophistication",
        }

        hair_detail = hair_descriptions.get(hair_length, hair_descriptions["Medium"])
        parts.append(
            f"Her hair is {hair_color.lower()} in color, {hair_length.lower()} in length and {hair_texture.lower()} in texture, {hair_detail}"
        )

        # Eyes with detailed description
        eyes = physical.get("eyes", {})
        eye_color = eyes.get("color", "brown")
        eye_shape = eyes.get("shape", "almond")

        eye_descriptions = {
            "Brown": "deep and expressive with warm undertones",
            "Blue": "vivid and striking with crystalline clarity",
            "Green": "vibrant and captivating with jewel-like intensity",
            "Hazel": "multifaceted with golden and green flecks",
            "Amber": "warm and luminous with honey-golden depths",
            "Gray": "cool and penetrating with silver undertones",
        }

        eye_detail = eye_descriptions.get(eye_color, "striking and expressive")
        parts.append(
            f"Her eyes are {eye_color.lower()} and {eye_shape.lower()}-shaped, {eye_detail}, drawing attention with their natural allure"
        )

        # Skin tone
        skin = physical.get("skin_tone", "natural")
        skin_descriptions = {
            "Warm olive": "has a warm olive complexion that glows with natural radiance and health",
            "Porcelain": "features porcelain skin with delicate, almost translucent quality",
            "Caramel": "boasts a rich caramel skin tone that radiates warmth and vitality",
            "Natural": "has beautiful, natural skin with even texture and healthy appearance",
            "Bronze": "possesses a stunning bronze complexion that catches the light beautifully",
        }

        skin_detail = skin_descriptions.get(
            skin, f"has beautiful {skin.lower()} skin with natural radiance"
        )
        parts.append(f"She {skin_detail}")

        # Face shape and distinctive features
        face_shape = physical.get("face_shape", "")
        distinctive = physical.get("distinctive_features", "")

        if face_shape:
            parts.append(
                f"Her face has an {face_shape.lower()}, creating a naturally photogenic silhouette"
            )

        if distinctive and distinctive != "Unique natural beauty":
            parts.append(f"Notable features include: {distinctive}")

        return " ".join(parts)

    def get_lighting_description(self, pose_type: str) -> str:
        """Get professional lighting description for each pose"""
        lighting_specs = {
            "front": """
            Lighting: Soft diffused studio lighting setup with a large octagonal softbox positioned 
            directly in front and slightly above eye level, approximately 45 degrees from camera axis. 
            A white reflector positioned below chin level provides subtle fill, eliminating harsh shadows 
            while maintaining natural dimensionality. The key light creates gentle, flattering illumination 
            that emphasizes cheekbones without creating deep shadows. Color temperature is calibrated to 
            5600K daylight balance, ensuring accurate skin tone reproduction. Background receives minimal 
            light, creating subtle separation between subject and backdrop.
            """,
            "angle": """
            Lighting: Rembrandt-style lighting with key light positioned at 45 degrees to the subject's 
            left side and elevated 30 degrees above eye level. This creates the characteristic triangular 
            highlight on the cheek opposite the light source, adding depth and dimension to the facial 
            structure. A silver reflector on the shadow side provides controlled fill at approximately 
            2:1 lighting ratio. A subtle hair light from behind and above adds separation and dimension 
            to the hair. The lighting sculpts the face, emphasizing cheekbones and creating a sense of 
            three-dimensionality while maintaining a flattering, approachable quality.
            """,
            "natural": """
            Lighting: Natural window light from a large north-facing window providing soft, diffused 
            illumination with no harsh shadows. The light wraps around the subject creating gentle 
            transitions between highlights and shadows. Positioned at approximately 30 degrees from 
            camera axis, the window light creates subtle modeling while maintaining an authentic, 
            lifestyle feel. A white v-board reflector opposite the window adds soft fill to shadow 
            areas. The color temperature of 5500K natural daylight renders skin tones with perfect 
            accuracy. This lighting creates an intimate, approachable atmosphere that feels genuine 
            and unforced.
            """,
        }

        return " ".join(lighting_specs.get(pose_type, lighting_specs["front"]).split())

    def get_technical_specs(self) -> str:
        """Get professional camera and technical specifications"""
        return """
        Technical Specifications: Captured with professional-grade equipment using a Sony A7R IV 
        full-frame mirrorless camera paired with a Zeiss Batis 85mm f/1.8 lens, the gold standard 
        for portrait photography. The lens is set to f/2.0 to create a beautifully shallow depth 
        of field that isolates the subject from the background while maintaining tack-sharp focus 
        on the eyes. ISO is set to 100 for maximum image quality and dynamic range. Shutter speed 
        is 1/160s to eliminate any motion blur while maintaining natural appearance. 
        
        The image is rendered in photorealistic 8K resolution with exceptional detail in every 
        element - individual strands of hair, the subtle texture of skin with visible pores and 
        natural imperfections, fine details in fabric and accessories. The color grading maintains 
        natural skin tones with subtle warmth, professional contrast that adds depth without 
        looking overprocessed. The background is a smooth, neutral gradient that provides 
        separation without distraction. 
        
        Post-processing includes subtle skin retouching that maintains natural texture while 
        removing temporary blemishes, color correction for accurate representation, and contrast 
        optimization that enhances depth. The final image has the quality of a high-end editorial 
        portrait suitable for magazine covers or luxury brand campaigns.
        """

    def get_composition_description(self, pose_type: str, name: str) -> str:
        """Get composition and posing description"""
        compositions = {
            "front": f"""
            Composition: Classic head-and-shoulders portrait with {name} positioned squarely facing 
            the camera, shoulders aligned with the frame. The composition follows the rule of thirds 
            with eyes positioned along the upper horizontal third line, creating a naturally engaging 
            focal point. The frame captures from mid-chest upward, providing context while keeping 
            focus on facial features. Head is straight with minimal tilt, creating a sense of directness 
            and confidence. Expression is neutral with a soft, natural smile - lips gently closed, 
            eyes alert and engaged with the camera. This frontal approach creates the most accurate 
            representation for facial recognition and reference purposes.
            """,
            "angle": f"""
            Composition: Elegant three-quarter view with {name}'s body at a 45-degree angle to the 
            camera while head turns back toward the lens, creating a dynamic yet natural pose. This 
            positioning reveals the full structure of the face while maintaining eye contact with 
            the viewer. The composition emphasizes cheekbones and jawline through the angular 
            perspective, adding dimension and visual interest. Shoulders remain relaxed with a subtle 
            turn that creates elegant lines. Expression features a gentle, engaging smile that 
            reaches the eyes, creating warmth and approachability. This angle is universally 
            flattering and provides excellent reference for three-dimensional facial structure.
            """,
            "natural": f"""
            Composition: Candid-inspired portrait capturing {name} in a relaxed, natural moment. 
            The pose is asymmetrical and organic, with a slight lean that creates visual interest 
            without appearing posed. Head is gently tilted, creating a sense of spontaneity and 
            approachability. The frame captures a three-quarter view that shows personality while 
            maintaining clarity of features. Expression is warm and genuine with a natural smile 
            that lights up the face - eyes crinkled slightly at the corners, genuine happiness 
            evident. This composition prioritizes personality and authenticity, creating an image 
            that feels like a captured moment rather than a formal portrait, perfect for showing 
            the subject's natural charisma and warmth.
            """,
        }

        return " ".join(compositions.get(pose_type, compositions["front"]).split())

    def get_style_atmosphere(self, persona: Dict, pose_type: str) -> str:
        """Get style and atmosphere description"""
        style_persona = persona.get("style_persona", {})
        aesthetic = style_persona.get("aesthetic", "sophisticated elegance")

        atmosphere_specs = {
            "front": f"""
            Style & Atmosphere: The image embodies {aesthetic} with a timeless, editorial quality. 
            The overall mood is sophisticated and confident, conveying professionalism while maintaining 
            approachability. The aesthetic is clean and modern with subtle luxury undertones. 
            This is the definitive reference image - the most important of the three for maintaining 
            consistency across all future generations.
            """,
            "angle": f"""
            Style & Atmosphere: Capturing {aesthetic} with emphasis on dimensionality and structure. 
            The mood is engaging and dynamic, showing the subject's charisma from a new perspective. 
            The aesthetic maintains the luxury feel while adding depth and sophistication. 
            This angle provides crucial three-dimensional information that helps maintain consistency 
            when the subject is viewed from different perspectives in generated content.
            """,
            "natural": f"""
            Style & Atmosphere: Authentic {aesthetic} with emphasis on genuine personality and warmth. 
            The mood is inviting and approachable, capturing the subject's natural charm. The aesthetic 
            feels candid and real, as if photographed during a genuine moment of happiness. 
            This image is essential for showing the subject's personality and ensuring generated 
            content has emotional authenticity and warmth.
            """,
        }

        return " ".join(
            atmosphere_specs.get(pose_type, atmosphere_specs["front"]).split()
        )

    def create_premium_flux_prompt(self, persona: Dict, pose_type: str) -> str:
        """Create cinema-grade FLUX prompt with maximum detail"""

        name = persona["name"]
        age = persona["age"]
        ethnicity = persona["ethnicity"]
        nationality = persona["nationality"]

        # Build the comprehensive prompt
        sections = [
            f"Subject: Professional portrait photograph of {name}, a {age}-year-old {ethnicity} woman with {nationality} heritage.",
            f"Physical Description: {self.get_detailed_physical_description(persona)}",
            f"Composition & Pose: {self.get_composition_description(pose_type, name)}",
            f"{self.get_lighting_description(pose_type)}",
            f"{self.get_technical_specs()}",
            f"{self.get_style_atmosphere(persona, pose_type)}",
            "Critical Requirements: This image must show photorealistic quality with natural skin texture - every pore, fine line, and natural imperfection should be visible. Hair must appear as individual strands with natural variation. Eyes must have realistic catchlights and depth. The image should look like it was captured by a master portrait photographer, not generated by AI. Facial features must be consistent and distinctive, creating a recognizable individual who maintains their appearance across all three reference images. No artificial smoothness, no plastic appearance, no exaggerated features - only authentic, natural beauty captured with technical excellence.",
        ]

        # Combine all sections
        full_prompt = "\n\n".join(sections)

        # Clean up whitespace
        return " ".join(full_prompt.split())

    def generate_premium_batch_files(self):
        """Generate high-quality batch prompt files"""
        personas = self.load_personas()

        print(f"Generating PREMIUM FLUX prompts for {len(personas)} characters...")
        print("=" * 70)

        # Create separate files for each pose
        poses = [
            ("front", "01", "Front-facing definitive portrait"),
            ("angle", "02", "Three-quarter angle showing dimensionality"),
            ("natural", "03", "Natural expression capturing personality"),
        ]

        for pose_key, pose_num, pose_desc in poses:
            lines = []

            for persona in personas:
                char_id = persona["character_id"]
                name = persona["name"]

                # Generate premium prompt
                prompt = self.create_premium_flux_prompt(persona, pose_key)

                # Add metadata header
                lines.append(f"### {char_id} | {name} | IMAGE {pose_num} ###")
                lines.append(f"# Save as: {char_id}_face_{pose_num}.png")
                lines.append(f"# Description: {pose_desc}")
                lines.append("")
                lines.append(prompt)
                lines.append("")
                lines.append("=" * 70)
                lines.append("")

            # Save to file
            output_file = self.output_dir / f"prompts_premium_{pose_key}.txt"
            with open(output_file, "w", encoding="utf-8") as f:
                f.write(f"PREMIUM FLUX PROMPTS - {pose_key.upper()} POSES\n")
                f.write(f"Total Characters: {len(personas)}\n")
                f.write(f"Prompt Quality: Cinema-grade with maximum detail\n")
                f.write("=" * 70 + "\n\n")
                f.write("\n".join(lines))

            print(f"[OK] {output_file.name}")
            print(f"  - {len(personas)} premium prompts")
            print(f"  - {pose_desc}")
            print(f"  - ~{len(lines)} lines")

        # Create master index with character details
        index_file = self.output_dir / "prompts_premium_index.txt"
        with open(index_file, "w", encoding="utf-8") as f:
            f.write("PREMIUM FLUX PROMPT INDEX\n")
            f.write("=" * 70 + "\n\n")
            f.write(f"Total Characters: {len(personas)}\n")
            f.write(f"Total Images: {len(personas) * 3}\n")
            f.write(f"Prompt Quality: Cinema-grade with exceptional detail\n")
            f.write(f"Optimized For: FLUX.1 Dev FP8\n")
            f.write(f"Generation Time: ~30 seconds per image (RTX 4090)\n\n")
            f.write("FILES:\n")
            f.write("  prompts_premium_front.txt - Front-facing portraits\n")
            f.write("  prompts_premium_angle.txt - Three-quarter angles\n")
            f.write("  prompts_premium_natural.txt - Natural expressions\n\n")
            f.write("=" * 70 + "\n\n")
            f.write("CHARACTER LIST:\n\n")

            for i, persona in enumerate(personas, 1):
                char_id = persona["character_id"]
                name = persona["name"]
                age = persona["age"]
                ethnicity = persona["ethnicity"]
                niche = persona.get("niche", "")

                f.write(f"{i:2d}. {char_id}: {name}\n")
                f.write(f"    {age}-year-old {ethnicity}")
                if niche:
                    f.write(f" | {niche}")
                f.write("\n\n")

        print(f"\n[OK] {index_file.name}")

        # Create usage guide
        print(f"\n{'=' * 70}")
        print("PREMIUM PROMPT FEATURES:")
        print(f"{'=' * 70}")
        print("[OK] Detailed physical descriptions with specific measurements")
        print("[OK] Professional lighting setups (Rembrandt, studio, natural)")
        print("[OK] Camera specs: Sony A7R IV + Zeiss 85mm f/1.8 at f/2.0")
        print("[OK] Technical details: ISO 100, 1/160s, 5600K color temp")
        print("[OK] Photorealistic 8K with natural skin texture")
        print("[OK] Composition guidelines (rule of thirds, framing)")
        print("[OK] Style and atmosphere descriptions")
        print("[OK] Critical requirements for consistency")
        print(f"{'=' * 70}")
        print("\nUSAGE:")
        print("1. Install WAS Node Suite:")
        print("   bash scripts/install_was_nodes.sh")
        print("\n2. Use automated workflow:")
        print("   workflows/flux_automated_reference_generator.json")
        print("   (Update file paths to use prompts_premium_*.txt)")
        print(f"{'=' * 70}")


if __name__ == "__main__":
    gen = PremiumFluxPromptGenerator()
    gen.generate_premium_batch_files()

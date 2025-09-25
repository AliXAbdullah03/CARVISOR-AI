import io
import base64
from datetime import datetime
from typing import List, Dict, Any
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.platypus import Image as RLImage  # ReportLab Image
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from PIL import Image as PILImage  # PIL Image
import os

class CarDamageReportGenerator:
    """
    Professional PDF report generator for car damage detection results
    """
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.setup_custom_styles()
        self.class_templates = self.get_class_templates()
    
    def setup_custom_styles(self):
        """Setup custom paragraph styles for the report"""
        # Title style
        self.title_style = ParagraphStyle(
            'CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=colors.darkblue,
            fontName='Helvetica-Bold'
        )
        
        # Subtitle style
        self.subtitle_style = ParagraphStyle(
            'CustomSubtitle',
            parent=self.styles['Heading2'],
            fontSize=16,
            spaceAfter=20,
            alignment=TA_CENTER,
            textColor=colors.darkred,
            fontName='Helvetica-Bold'
        )
        
        # Section header style
        self.section_style = ParagraphStyle(
            'SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=14,
            spaceAfter=12,
            spaceBefore=12,
            textColor=colors.darkblue,
            fontName='Helvetica-Bold'
        )
        
        # Normal text style
        self.normal_style = ParagraphStyle(
            'CustomNormal',
            parent=self.styles['Normal'],
            fontSize=10,
            spaceAfter=6,
            fontName='Helvetica'
        )
        
        # Damage item style
        self.damage_style = ParagraphStyle(
            'DamageItem',
            parent=self.styles['Normal'],
            fontSize=12,
            spaceAfter=8,
            leftIndent=20,
            textColor=colors.red,
            fontName='Helvetica-Bold'
        )
    
    def get_class_templates(self) -> Dict[str, str]:
        """Get professional templates for each car part class"""
        return {
            "Bonnet": """
            <b>BONNET DAMAGE ASSESSMENT</b><br/>
            The bonnet (hood) is a critical component that protects the engine compartment. 
            Damage to the bonnet can affect:<br/>
            • Structural integrity of the vehicle<br/>
            • Engine protection and cooling<br/>
            • Vehicle aerodynamics<br/>
            • Overall safety in case of collision<br/><br/>
            <i>Recommendation: Immediate inspection by certified technician required.</i>
            """,
            
            "Bumper": """
            <b>BUMPER DAMAGE ASSESSMENT</b><br/>
            The bumper serves as the first line of defense in low-speed impacts. 
            Damage assessment includes:<br/>
            • Impact absorption capability<br/>
            • Sensor functionality (if equipped)<br/>
            • Paint and finish integrity<br/>
            • Structural mounting points<br/><br/>
            <i>Recommendation: Evaluate impact sensors and structural integrity.</i>
            """,
            
            "Dickey": """
            <b>TRUNK/BOOT DAMAGE ASSESSMENT</b><br/>
            The trunk (dickey) damage affects cargo security and vehicle aesthetics. 
            Considerations include:<br/>
            • Waterproofing and seal integrity<br/>
            • Locking mechanism functionality<br/>
            • Structural support for rear impact<br/>
            • Cargo space accessibility<br/><br/>
            <i>Recommendation: Test locking mechanism and check for water leaks.</i>
            """,
            
            "Door": """
            <b>DOOR DAMAGE ASSESSMENT</b><br/>
            Door damage can compromise passenger safety and vehicle security. 
            Key areas to evaluate:<br/>
            • Door alignment and operation<br/>
            • Window mechanism functionality<br/>
            • Lock and latch operation<br/>
            • Structural integrity for side impact protection<br/><br/>
            <i>Recommendation: Test all door functions and structural integrity.</i>
            """,
            
            "Fender": """
            <b>FENDER DAMAGE ASSESSMENT</b><br/>
            Fender damage affects wheel protection and vehicle aesthetics. 
            Assessment covers:<br/>
            • Wheel and tire clearance<br/>
            • Paint and corrosion protection<br/>
            • Structural attachment points<br/>
            • Aerodynamic efficiency<br/><br/>
            <i>Recommendation: Check wheel alignment and fender mounting.</i>
            """,
            
            "Light": """
            <b>LIGHT ASSEMBLY DAMAGE ASSESSMENT</b><br/>
            Light damage impacts visibility and safety compliance. 
            Evaluation includes:<br/>
            • Bulb and socket functionality<br/>
            • Lens clarity and integrity<br/>
            • Electrical connections<br/>
            • Regulatory compliance for road use<br/><br/>
            <i>Recommendation: Test all lighting functions and replace if necessary.</i>
            """,
            
            "Windsheild": """
            <b>WINDSHIELD DAMAGE ASSESSMENT</b><br/>
            Windshield damage is critical for driver visibility and safety. 
            Assessment focuses on:<br/>
            • Structural integrity and crack propagation<br/>
            • Driver visibility impairment<br/>
            • Safety glass integrity<br/>
            • Weather sealing and water leaks<br/><br/>
            <i>Recommendation: Immediate replacement required if visibility is compromised.</i>
            """
        }
    
    def create_damage_summary(self, results: List[Dict[str, Any]]) -> str:
        """Create a summary of all detected damage"""
        total_damage = sum(result.get('damage_count', 0) for result in results)
        images_with_damage = sum(1 for result in results if result.get('has_damage', False))
        
        # Collect all unique damage types
        all_damage_types = set()
        for result in results:
            for detection in result.get('detections', []):
                all_damage_types.add(detection.get('class_name', 'Unknown'))
        
        damage_types_list = sorted(list(all_damage_types))
        
        summary_html = f"""
        <b>DAMAGE DETECTION SUMMARY</b><br/><br/>
        • <b>Total Images Processed:</b> {len(results)}<br/>
        • <b>Images with Damage:</b> {images_with_damage}<br/>
        • <b>Total Damage Detected:</b> {total_damage}<br/>
        • <b>Damage Types Found:</b> {', '.join(damage_types_list) if damage_types_list else 'None'}<br/><br/>
        """
        
        if total_damage > 0:
            summary_html += "<b>⚠️ DAMAGE DETECTED - PROFESSIONAL INSPECTION RECOMMENDED</b>"
        else:
            summary_html += "<b>✅ NO DAMAGE DETECTED - VEHICLE APPEARS TO BE IN GOOD CONDITION</b>"
        
        return summary_html
    
    def create_detailed_findings(self, results: List[Dict[str, Any]]) -> List[Paragraph]:
        """Create detailed findings section"""
        findings = []
        
        findings.append(Paragraph("DETAILED FINDINGS", self.section_style))
        
        for i, result in enumerate(results, 1):
            filename = result.get('filename', f'Image {i}')
            detections = result.get('detections', [])
            damage_count = len(detections)
            
            if damage_count > 0:
                findings.append(Paragraph(f"<b>Image {i}: {filename}</b>", self.damage_style))
                findings.append(Paragraph(f"Damage Count: {damage_count}", self.normal_style))
                
                for j, detection in enumerate(detections, 1):
                    class_name = detection.get('class_name', 'Unknown')
                    confidence = detection.get('confidence', 0)
                    
                    findings.append(Paragraph(
                        f"• {class_name} (Confidence: {confidence:.2f})", 
                        self.normal_style
                    ))
                
                findings.append(Spacer(1, 12))
        
        return findings
    
    def create_class_assessments(self, results: List[Dict[str, Any]]) -> List[Paragraph]:
        """Create detailed assessments for each detected class"""
        assessments = []
        
        # Collect all unique damage classes
        detected_classes = set()
        for result in results:
            for detection in result.get('detections', []):
                class_name = detection.get('class_name', 'Unknown')
                if class_name in self.class_templates:
                    detected_classes.add(class_name)
        
        if detected_classes:
            assessments.append(Paragraph("DAMAGE ASSESSMENT BY COMPONENT", self.section_style))
            
            for class_name in sorted(detected_classes):
                assessments.append(Paragraph(
                    self.class_templates[class_name], 
                    self.normal_style
                ))
                assessments.append(Spacer(1, 20))
        
        return assessments
    
    def generate_report(
        self, 
        results: List[Dict[str, Any]], 
        output_path: str = None
    ) -> bytes:
        """
        Generate a professional PDF report
        
        Args:
            results: List of detection results
            output_path: Optional path to save the PDF file
            
        Returns:
            PDF content as bytes
        """
        # Create PDF in memory
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=1*inch)
        
        # Build the story (content)
        story = []
        
        # Title
        story.append(Paragraph("CAR DAMAGE DETECTION REPORT", self.title_style))
        story.append(Spacer(1, 20))
        
        # Report info
        report_date = datetime.now().strftime("%B %d, %Y at %I:%M %p")
        story.append(Paragraph(f"<b>Report Generated:</b> {report_date}", self.normal_style))
        story.append(Paragraph("<b>Generated by:</b> AI Car Damage Detection System", self.normal_style))
        story.append(Spacer(1, 30))
        
        # Damage summary
        summary_html = self.create_damage_summary(results)
        story.append(Paragraph(summary_html, self.subtitle_style))
        story.append(Spacer(1, 20))
        
        # Detailed findings
        story.extend(self.create_detailed_findings(results))
        story.append(Spacer(1, 20))
        
        # Class assessments
        story.extend(self.create_class_assessments(results))
        story.append(Spacer(1, 20))
        
        # Images section
        if any(result.get('has_damage', False) for result in results):
            story.append(Paragraph("DETECTED DAMAGE IMAGES", self.section_style))
            
            for i, result in enumerate(results, 1):
                if result.get('has_damage', False):
                    filename = result.get('filename', f'Image {i}')
                    processed_image_base64 = result.get('processed_image_base64', '')
                    
                    if processed_image_base64:
                        try:
                            # Decode base64 image
                            image_data = base64.b64decode(processed_image_base64)
                            
                            # Add image title
                            story.append(Paragraph(f"<b>{filename} - Annotated Detection Results</b>", self.normal_style))
                            
                            # Get image dimensions using PIL
                            pil_image = PILImage.open(io.BytesIO(image_data))
                            original_width, original_height = pil_image.size
                            
                            # Calculate scaled dimensions
                            img_width = 6 * inch
                            img_height = (original_height / original_width) * img_width
                            
                            # Limit height to avoid page overflow
                            if img_height > 4 * inch:
                                img_height = 4 * inch
                                img_width = (original_width / original_height) * img_height
                            
                            # Create temporary file for ReportLab
                            import tempfile
                            with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as temp_file:
                                temp_file.write(image_data)
                                temp_path = temp_file.name
                            
                            # Use file path with ReportLab
                            story.append(RLImage(temp_path, width=img_width, height=img_height))
                            
                            # Store temp path for cleanup after PDF generation
                            if not hasattr(self, '_temp_files'):
                                self._temp_files = []
                            self._temp_files.append(temp_path)
                            story.append(Spacer(1, 20))
                            
                        except Exception as e:
                            print(f"Error adding image {filename}: {e}")
                            story.append(Paragraph(f"<i>Image {filename} could not be displayed</i>", self.normal_style))
        
        # Footer
        story.append(Spacer(1, 30))
        story.append(Paragraph(
            "<b>DISCLAIMER:</b> This report is generated by an AI system and should be used as a preliminary assessment. "
            "A professional inspection by a certified technician is recommended for accurate damage evaluation and repair estimates.",
            self.normal_style
        ))
        
        # Build PDF
        doc.build(story)
        
        # Get PDF content
        pdf_content = buffer.getvalue()
        buffer.close()
        
        # Clean up temporary files
        if hasattr(self, '_temp_files'):
            for temp_path in self._temp_files:
                if os.path.exists(temp_path):
                    try:
                        os.unlink(temp_path)
                    except Exception as e:
                        print(f"Warning: Could not delete temp file {temp_path}: {e}")
            self._temp_files = []
        
        # Save to file if path provided
        if output_path:
            with open(output_path, 'wb') as f:
                f.write(pdf_content)
        
        return pdf_content
    
    def generate_success_message(self, results: List[Dict[str, Any]]) -> str:
        """Generate a success message similar to the requested format"""
        total_damage = sum(result.get('damage_count', 0) for result in results)
        
        if total_damage > 0:
            # Collect all unique damage types
            all_damage_types = set()
            for result in results:
                for detection in result.get('detections', []):
                    all_damage_types.add(detection.get('class_name', 'Unknown'))
            
            damage_types_list = sorted(list(all_damage_types))
            
            message = "✅ Detection completed successfully!\n"
            message += f"🔍 Damage detected:\n"
            for damage_type in damage_types_list:
                message += f"   • {damage_type}\n"
            message += f"📊 Results saved to: car_damage_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        else:
            message = "✅ Detection completed successfully!\n"
            message += "🔍 No damage detected - Vehicle appears to be in good condition\n"
            message += f"📊 Results saved to: car_damage_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        
        return message

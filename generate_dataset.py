import os
import pandas as pd
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

def make_data_dir():
    os.makedirs('data', exist_ok=True)

def generate_pdf():
    pdf_path = os.path.join('data', 'NDMA_National_Cyclone_Management_Guidelines.pdf')
    doc = SimpleDocTemplate(pdf_path, pagesize=letter, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle('TitleStyle', parent=styles['Heading1'], fontSize=18, leading=22, textColor=colors.HexColor('#1E3A8A'))
    h2_style = ParagraphStyle('H2Style', parent=styles['Heading2'], fontSize=14, leading=18, textColor=colors.HexColor('#2563EB'))
    h3_style = ParagraphStyle('H3Style', parent=styles['Heading3'], fontSize=11, leading=14, textColor=colors.HexColor('#1F2937'))
    body_style = ParagraphStyle('BodyStyle', parent=styles['Normal'], fontSize=9.5, leading=13, textColor=colors.HexColor('#374151'))
    
    story = []
    
    story.append(Paragraph("<b>NATIONAL DISASTER MANAGEMENT AUTHORITY (NDMA)</b>", title_style))
    story.append(Paragraph("<b>Guidelines for Management of Cyclonic Storms & Coastal Hazards</b>", h2_style))
    story.append(Spacer(1, 10))
    
    story.append(Paragraph("<b>Section 1: Cyclone Warning Stages & Communication Protocols</b>", h2_style))
    story.append(Paragraph("The India Meteorological Department (IMD) in coordination with NDMA operates a standardized four-stage cyclone warning system for coastal vulnerability zones:", body_style))
    story.append(Spacer(1, 6))
    
    stages_text = """
    <b>1. Stage 1 - Pre-Cyclone Watch:</b> Issued 72 hours in advance of expected disturbance formation. Alerts state nodal officers and emergency services.<br/>
    <b>2. Stage 2 - Cyclone Alert:</b> Issued 48 hours prior to expected landfall. Specifies probable impact zone, coastal sectors at risk, and initial precautionary advisories.<br/>
    <b>3. Stage 3 - Cyclone Warning:</b> Issued 24 hours prior to landfall. Provides precise track predictions, estimated storm surge height, wind speed bands, and mandatory evacuation directives.<br/>
    <b>4. Stage 4 - Post-Landfall Outlook:</b> Issued 12 hours prior to landfall and maintained during crossing. Details inland gale warnings, flash flood risks, and emergency relief mobilization instructions.
    """
    story.append(Paragraph(stages_text, body_style))
    story.append(Spacer(1, 12))
    
    story.append(Paragraph("<b>Section 2: Evacuation Directives & Shelter Readiness</b>", h2_style))
    story.append(Paragraph("Mandatory evacuation guidelines for high-risk coastal sectors during severe cyclonic conditions:", body_style))
    story.append(Spacer(1, 6))
    
    evac_text = """
    <b>Section 2.1 - Mandatory Evacuation Radius:</b> For Category 4 Severe Cyclonic Storms (sustained winds 130-180 km/h), a mandatory evacuation zone within a 10 km radius of the coastline must be enforced. Population relocation must be completed 12 hours before anticipated landfall.<br/><br/>
    <b>Section 2.2 - Shelter Elevation & Capacity Standards:</b> Multi-purpose cyclone shelters (MPCS) must be built at an elevation of at least +15 meters above Mean Sea Level (MSL) to withstand extreme storm surge inundation. Each shelter complex must provide a minimum space allotment of 3.5 square meters per evacuee, equipped with backup solar-diesel hybrid microgrids and dual-stage water filtration.
    """
    story.append(Paragraph(evac_text, body_style))
    story.append(Spacer(1, 12))
    
    story.append(Paragraph("<b>Section 3: Medical Emergency Preparedness & Sanitation</b>", h2_style))
    med_text = """
    <b>Section 3.1 - Field Hospitals:</b> Deployment of 50-bed modular mobile field units within 3 hours of Stage 3 warning issuance.<br/>
    <b>Section 3.2 - Water Purification Standards:</b> Drinking water distributed in emergency relief camps must undergo chlorination at a dosage of 5 mg/liter (or 2 tablets of 2.5g sodium dichloroisocyanurate per 1,000 liters) with a minimum contact time of 30 minutes. Free residual chlorine must be verified at 0.5 mg/L prior to distribution to prevent cholera and gastroenteritis outbreaks.
    """
    story.append(Paragraph(med_text, body_style))
    
    doc.build(story)
    print("Generated PDF:", pdf_path)

def generate_sop():
    sop_path = os.path.join('data', 'SOP_Disaster_Response_Protocol.md')
    content = """# STANDARD OPERATING PROCEDURE (SOP): MULTI-HAZARD DISASTER RESPONSE PROTOCOL

Document Reference: SOP-NDMA-2026-V4
Effective Date: January 2026

---

## 1. Incident Command Structure (ICS) Activation Levels

The Incident Command Structure (ICS) organizes multi-agency response operations into standardized operational tiers:

- **ICS Level 1 (Local Incident):** Minor localized emergency manageable by local fire and municipal teams.
- **ICS Level 2 (Regional Emergency):** Multi-district impact requiring regional coordination and state assistance.
- **ICS Level 3 (Major Catastrophe):** Activated when multi-district impact affects > 100,000 citizens, or when a formal state/national emergency declaration is triggered by the State Disaster Management Authority (SDMA). Level 3 mandates full deployment of National Disaster Response Force (NDRF) batallions and military support units.

---

## 2. Standard Operating Procedure for Earthquake Search & Rescue (USAR)

### 2.1 Immediate Deployment & Triage Strategy
1. **First Response Window (0-60 Mins):** Mobilize Urban Search & Rescue (USAR) task forces equipped with acoustic listening devices, thermal imaging sensors, and rescue K9 units.
2. **Medical Triage Protocol:** Medical officers must apply START (Simple Triage and Rapid Treatment) triage tag coding:
   - **RED (Immediate):** Critical life-threatening injuries requiring immediate surgery or airway stabilization.
   - **YELLOW (Delayed):** Serious injuries stable for up to 2 hours.
   - **GREEN (Minor):** Ambulatory walking wounded.
   - **BLACK (Expectant):** Deceased or non-survivable injuries.
3. **Crush Injury Protocol:** Field paramedics must administer intravenous saline fluids prior to extricating trapped victims with crush injuries to prevent fatal reperfusion hyperkalemia.

---

## 3. Standard Operating Procedure for Chemical Hazard (HAZMAT) Containment

### 3.1 Personal Protective Equipment (PPE) Mandatory Mandate
For Level A toxic chemical spills and industrial gas leaks (e.g., anhydrous ammonia, chlorine gas), responder teams must wear:
- Level A vapor-protective fully encapsulated chemical suit.
- Positive-pressure Self-Contained Breathing Apparatus (SCBA).
- Inner and outer butyl rubber chemical-resistant gloves.
- Steel-toe CBRN protective boots.

### 3.2 Hot Zone Exclusion & Containment
- Establish a minimum safety perimeter of 500 meters upwind and 1,000 meters downwind.
- Deploy fog nozzles for vapor cloud suppression and absorbent booms for liquid spill bunding.

---

## 4. Standard Operating Procedure for Flood Inundation & Rescue

- **Rapid Dewatering Operations:** Dewatering pumps above 75 HP must be stationed at designated low-lying urban nodes.
- **Boat Rescue Logistics:** Inflatable rubber boats (IRBs) equipped with 40 HP outboard motors must operate in teams of two, carrying a maximum payload of 8 evacuees plus 2 crew members per trip.
"""
    with open(sop_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("Generated SOP:", sop_path)

def generate_excel():
    excel_path = os.path.join('data', 'Disaster_Resource_Inventory.xlsx')
    
    shelters_df = pd.DataFrame([
        {"District": "District East (Coastal Zone A)", "Shelter_ID": "MPCS-E-01", "Facility_Name": "Sunrise Coastal Shelter Complex", "Capacity_Persons": 5000, "Solar_Grid_KW": 50, "Filtration_System": "Dual RO + UV", "Status": "Fully Operational"},
        {"District": "District East (Coastal Zone A)", "Shelter_ID": "MPCS-E-02", "Facility_Name": "Harbor High Evacuation Hub", "Capacity_Persons": 6000, "Solar_Grid_KW": 75, "Filtration_System": "Dual RO + UV", "Status": "Fully Operational"},
        {"District": "District East (Coastal Zone A)", "Shelter_ID": "MPCS-E-03", "Facility_Name": "Marine Bay Multipurpose Center", "Capacity_Persons": 4000, "Solar_Grid_KW": 40, "Filtration_System": "Ultrafiltration", "Status": "Fully Operational"},
        {"District": "District North", "Shelter_ID": "MPCS-N-01", "Facility_Name": "North Hill Community Defense Center", "Capacity_Persons": 3500, "Solar_Grid_KW": 30, "Filtration_System": "RO System", "Status": "Fully Operational"},
        {"District": "District South", "Shelter_ID": "MPCS-S-01", "Facility_Name": "South River Relief Center", "Capacity_Persons": 4200, "Solar_Grid_KW": 45, "Filtration_System": "Dual RO", "Status": "Fully Operational"}
    ])
    
    equipment_df = pd.DataFrame([
        {"Warehouse_Location": "Central Warehouse B", "Item_Category": "Water Drainage", "Item_Description": "Heavy Duty 100 HP Dewatering Pump", "Quantity_Available": 45, "Unit_of_Measure": "Units", "Condition": "Ready for Deployment"},
        {"Warehouse_Location": "Central Warehouse B", "Item_Category": "Communication", "Item_Description": "Iridium Extreme 9575 Satellite Phone", "Quantity_Available": 28, "Unit_of_Measure": "Units", "Condition": "Fully Charged & Configured"},
        {"Warehouse_Location": "Central Warehouse B", "Item_Category": "Power Supply", "Item_Description": "50 kVA Diesel Silent Generator", "Quantity_Available": 18, "Unit_of_Measure": "Units", "Condition": "Ready for Deployment"},
        {"Warehouse_Location": "Depot West", "Item_Category": "Rescue Craft", "Item_Description": "Inflatable Rubber Boat (IRB) with 40HP OBM", "Quantity_Available": 32, "Unit_of_Measure": "Boats", "Condition": "Operational"},
        {"Warehouse_Location": "Depot West", "Item_Category": "Search Equipment", "Item_Description": "Acoustic Seismic Life Detector Kit", "Quantity_Available": 12, "Unit_of_Measure": "Kits", "Condition": "Calibrated"}
    ])
    
    medical_df = pd.DataFrame([
        {"Medical_Depot": "Regional Trauma Stockpile Alpha", "Item_Name": "Sodium Dichloroisocyanurate Water Purification Tablets (2.5g)", "Quantity_Units": 50000, "Expiry_Date": "2028-12", "Cold_Chain_Required": "No"},
        {"Medical_Depot": "Regional Trauma Stockpile Alpha", "Item_Name": "Trauma Emergency Hemostatic Bandage Dressings", "Quantity_Units": 12000, "Expiry_Date": "2029-06", "Cold_Chain_Required": "No"},
        {"Medical_Depot": "Regional Trauma Stockpile Alpha", "Item_Name": "Tetanus Toxoid Vaccine Doses", "Quantity_Units": 8000, "Expiry_Date": "2027-08", "Cold_Chain_Required": "Yes (2-8 C)"}
    ])
    
    with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
        shelters_df.to_excel(writer, sheet_name='Emergency_Shelters', index=False)
        equipment_df.to_excel(writer, sheet_name='Equipment_Inventory', index=False)
        medical_df.to_excel(writer, sheet_name='Medical_Stockpiles', index=False)
        
    print("Generated Excel:", excel_path)

def generate_csv():
    csv_path = os.path.join('data', 'Emergency_Contacts_Directory.csv')
    contacts_df = pd.DataFrame([
        {
            "District_ID": "DIS-NORTH-01",
            "District_Name": "District North",
            "Nodal_Officer_Name": "Rajesh Verma",
            "Role": "Primary Nodal Contact Officer & Flood Control Director",
            "Phone_Number": "+91-98765-43210",
            "Emergency_Control_Room_Ext": "Ext-101",
            "Email": "rverma.ndma@gov.in",
            "Duty_Shift": "24x7 Emergency Cell"
        },
        {
            "District_ID": "DIS-EAST-02",
            "District_Name": "District East (Coastal Zone A)",
            "Nodal_Officer_Name": "Dr. Ananya Sen",
            "Role": "Cyclone Disaster Chief Coordinator",
            "Phone_Number": "+91-98765-88112",
            "Emergency_Control_Room_Ext": "Ext-204",
            "Email": "ananya.sen@ndma.gov.in",
            "Duty_Shift": "24x7 Emergency Cell"
        },
        {
            "District_ID": "DIS-SOUTH-03",
            "District_Name": "District South",
            "Nodal_Officer_Name": "Vikramaditya Rao",
            "Role": "USAR Response Commander & Logistics Head",
            "Phone_Number": "+91-98765-33445",
            "Emergency_Control_Room_Ext": "Ext-309",
            "Email": "vrao.ndma@gov.in",
            "Duty_Shift": "24x7 Emergency Cell"
        },
        {
            "District_ID": "DIS-WEST-04",
            "District_Name": "District West",
            "Nodal_Officer_Name": "Meera Nair",
            "Role": "HAZMAT & Chemical Emergency Specialist",
            "Phone_Number": "+91-98765-77990",
            "Emergency_Control_Room_Ext": "Ext-412",
            "Email": "meera.nair@ndma.gov.in",
            "Duty_Shift": "24x7 Emergency Cell"
        }
    ])
    contacts_df.to_csv(csv_path, index=False)
    print("Generated CSV:", csv_path)

if __name__ == '__main__':
    make_data_dir()
    generate_pdf()
    generate_sop()
    generate_excel()
    generate_csv()
    print("All dataset files successfully generated in data/")

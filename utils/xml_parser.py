import xml.etree.ElementTree as ET
import re

def parse_jira_xml(file_content: str) -> dict:
    """
    Parses a Jira User Story XML export.
    Returns a dictionary with keys: 'summary', 'description', 'acceptance_criteria', 'priority'.
    """
    try:
        root = ET.fromstring(file_content)
        
        # Namespaces can be tricky in Jira XML, we'll try to find elements loosely or use standard RSS item paths
        # Jira exports are usually RSS 2.0
        
        item = root.find(".//item")
        if item is None:
            return {"error": "No issue found in XML"}
            
        summary = item.find("summary").text if item.find("summary") is not None else ""
        if not summary:
            title = item.find("title").text if item.find("title") is not None else ""
            summary = title
        description = item.find("description").text if item.find("description") is not None else ""
        priority = item.find("priority").text if item.find("priority") is not None else "Normal"
        
        # Acceptance Criteria is often a custom field. 
        # For this POC, we will look for a customfield that might contain it, 
        # OR (simpler) assume it's part of the description or a specific custom field name if known.
        # For now, let's extract all custom fields and see if we can heuristically find it, 
        # or just append custom fields to description for the LLM to sort out.
        
        customfields = item.find("customfields")
        ac_text = ""
        if customfields is not None:
             for cf in customfields.findall("customfield"):
                 name = cf.find("customfieldname").text
                 values = cf.find("customfieldvalues")
                 if values and values.find("customfieldvalue") is not None:
                     value = values.find("customfieldvalue").text
                     if name and "Acceptance Criteria" in name:
                         ac_text = value
                         break

        # Clean HTML from description/AC if present (Jira often exports HTML)
        description = remove_html_tags(description)
        ac_text = remove_html_tags(ac_text)

        return {
            "summary": summary,
            "description": description,
            "acceptance_criteria": ac_text,
            "priority": priority
        }
        
    except ET.ParseError as e:
        return {"error": f"XML Parse Error: {str(e)}"}

def remove_html_tags(text):
    if not text: return ""
    clean = re.compile('<.*?>')
    return re.sub(clean, '', text)

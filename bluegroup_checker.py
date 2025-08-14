import requests
import os
import xml.etree.ElementTree as ET

GROUP_NAME = os.getenv("GROUP_NAME", "iwhi-ai-users")
# xml_data = """<?xml version="1.0" encoding="UTF-8" ?>
#         <group>
#         <request>inAGroup</request>
#         <groupName>iwhi-ai-users</groupName>
#         <member>jerry.ypan@ibm.com</member>
#         <rc>0</rc>
#         <msg>Success</msg>
#         </group>
#         """
def in_group_check(email: str, group=GROUP_NAME) -> bool:
    try:
        endpoint = f"https://bluepages.ibm.com/tools/groups/groupsxml.wss?task=inAGroup&email={email}&group={group}&dept=0"
        response = requests.get(endpoint)       
        #print(response.content)        
        root = ET.fromstring(response.content)
        # Find text of <msg> tag, if "Success" then in group
        return root.findtext('msg') == 'Success'
    except Exception as e:
        print(f"Error checking group membership: {e}")
        return False
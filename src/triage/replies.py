TEMPLATES: dict[str, str] = {                                                                                                                                                                                                                                                                                
    "technical support": (
        "Thank you for reporting this technical issue. "                                                                                                                                                                                                                                                     
        "Our technical support engineers are reviewing the details and will follow up with troubleshooting steps."
    ),
    "product support": (
        "Thank you for contacting product support. "                                                                                                                                                                                                                                                         
        "A product specialist is checking your inquiry and will get back to you shortly."
    ),
    "customer service": (
        "Thank you for reaching out to customer service. "                                                                                                                                                                                                                                                   
        "We have logged your request and a representative will assist you soon."
    ),
    "it support": (
        "Thank you for contacting IT support. "                                                                                                                                                                                                                                                              
        "Our IT team has received your ticket and will investigate access or system details shortly."
    ),
    "billing and payments": (
        "Thank you for reaching out regarding billing and payments. "                                                                                                                                                                                                                                        
        "We have routed your request to our billing team to review your account and charges."
    ),
    "returns and exchanges": (
        "Thank you for contacting us about a return or exchange. "                                                                                                                                                                                                                                           
        "Our order support team will review your request and share the next steps."
    ),
    "service outages and maintenance": (
        "Thank you for reporting a potential service disruption. "                                                                                                                                                                                                                                           
        "Our operations team is checking system status and will provide an update as soon as possible."
    ),
    "sales and pre-sales": (
        "Thank you for your interest in our products. "                                                                                                                                                                                                                                                      
        "A sales specialist will review your questions and respond shortly."
    ),
    "human resources": (
        "Thank you for contacting Human Resources. "                                                                                                                                                                                                                                                         
        "Your message has been routed to an HR representative for confidential review."
    ),
    "general inquiry": (
        "Thank you for contacting support. "                                                                                                                                                                                                                                                                 
        "We have received your message and a team member will respond shortly."
    ),
}
                                                                                                                                                                                                                                                                                                                 
                                                                                                                                                                                                                                                                                                                 
def draft_reply(category: str) -> str:
    """Return a safe template reply for the predicted queue."""
    return TEMPLATES.get(category.strip().lower(), TEMPLATES["general inquiry"])
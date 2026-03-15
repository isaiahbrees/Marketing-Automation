"""
Target Company: Legacy Mechanical (Legacy Plumbing, Heating & Cooling)
Location: Noblesville, Indiana - Hamilton County
WHY CHOSEN: 25+ year established HVAC company with ONLY 171 Facebook likes and ~846 Instagram
followers — a massive social media gap for a business of this size and reputation.
Revenue justifies $2k/month: HVAC jobs avg $500–$5,000+; 5-10 social leads/month = full ROI.
"""

COMPANY_DATA = {
    "name": "Legacy Mechanical",
    "legal_name": "Legacy Plumbing, Heating & Cooling",
    "address": "1535 N 10th St",
    "city": "Noblesville",
    "state": "Indiana",
    "zip": "46060",
    "county": "Hamilton County",
    "phone": "317-219-7626",
    "website": "legacyheatandcool.com",
    "website_url": "https://legacyheatandcool.com",
    "email": "info@legacyheatandcool.com",
    "founded_years_ago": 25,
    "owner_name": "Jake",
    "employees": ["Jake", "Chris"],
    "business_type": "HVAC & Plumbing",
    "google_rating": 5.0,
    "review_count": 67,
    "american_standard_dealer": True,

    # Current (broken) social media presence — the GAP we fix
    "current_social": {
        "facebook_likes": 171,
        "facebook_url": "facebook.com/Legacyplumbingheatingandcooling",
        "instagram_followers": 846,
        "instagram_handle": "@LegacyHeating",
        "instagram_url": "instagram.com/LegacyHeating",
        "twitter_followers": 160,
        "twitter_handle": "@GPHNoblesville",
        "tiktok": None,
        "youtube": None,
        "linkedin": None,
    },

    # Target metrics after 6 months of automation
    "target_social": {
        "facebook_likes": 1500,
        "instagram_followers": 3500,
        "monthly_reach": 25000,
        "monthly_leads": 8,
        "monthly_bookings": 5,
    },

    "services": [
        "Furnace Installation",
        "Furnace Repair & Maintenance",
        "Air Conditioning Installation",
        "AC Repair & Tune-Up",
        "Heat Pump Installation",
        "Plumbing Services",
        "Water Heater Installation",
        "Boiler Service & Repair",
        "Indoor Air Quality Solutions",
        "24/7 Emergency HVAC & Plumbing",
        "HVAC Preventative Maintenance",
        "Ductwork Installation & Repair",
        "Thermostat Installation & Programming",
        "Gas Line Services",
    ],

    "service_areas": [
        "Noblesville", "Carmel", "Fishers", "Westfield",
        "Cicero", "Arcadia", "Atlanta", "Sheridan",
        "Hamilton County", "Indianapolis North"
    ],

    "unique_selling_points": [
        "Family-owned and operated for 25+ years",
        "Available 24 hours, 7 days a week, 365 days a year",
        "Fair, upfront pricing with absolutely no pressure",
        "American Standard Authorized Dealer",
        "5-star rated with 67 verified reviews",
        "Jake gives honest inspections — never oversells",
        "Same-day emergency service",
        "Residential and commercial properties",
        "Financing options available",
    ],

    "real_testimonials": [
        {
            "text": "Jake was upfront, fair with no pressure. I can't say enough about how much we recommend this local, family-run business!!! We did tons of research before deciding on Legacy Mechanical.",
            "author": "Satisfied Customer",
            "rating": 5,
        },
        {
            "text": "Legacy has been the most reasonable and trustworthy plumbing and HVAC company I have worked with. Jake always gives an honest inspection and fair prices for any repairs and installations.",
            "author": "Long-time Customer",
            "rating": 5,
        },
        {
            "text": "Professional, efficient, and did high-quality work. Very competitively priced compared to other quotes we received. Highly recommend!",
            "author": "Noblesville Homeowner",
            "rating": 5,
        },
        {
            "text": "Jake and Chris installed our new furnace and A/C in record time, worked efficiently to get the job done at a great price, and gave us tips on how to best use the system.",
            "author": "Hamilton County Family",
            "rating": 5,
        },
        {
            "text": "Had a water heater installed and the team was professional, efficient, and did high-quality work. Very competitively priced!",
            "author": "Westfield Resident",
            "rating": 5,
        },
    ],

    "brand": {
        # Navy blue — trustworthy, professional, established
        "primary_color": "#0B2D6B",
        "primary_color_light": "#1A4A9C",
        "primary_color_dark": "#061B42",
        # Orange — energetic, warm, action
        "accent_color": "#FF6B00",
        "accent_color_light": "#FF8C3A",
        "accent_color_dark": "#CC5200",
        # Neutrals
        "white": "#FFFFFF",
        "off_white": "#F5F8FF",
        "light_gray": "#E8EEFF",
        "dark_gray": "#1A1A2E",
        "text_dark": "#0D1B2A",
        # Star/rating color
        "gold": "#FFD700",
    },

    "hashtags_base": [
        "#HamiltonCounty", "#Noblesville", "#NoblesvilleIN",
        "#CarmelIN", "#FishersIN", "#WestfieldIN",
        "#LegacyMechanical", "#LegacyHVAC",
        "#HVAC", "#HVACService", "#Plumbing",
        "#HeatingAndCooling", "#IndianaBusiness",
        "#LocalBusiness", "#SmallBusiness",
        "#HomeImprovement", "#HomeOwner",
    ],

    "service_month": "April",  # Current campaign month
    "campaign_year": 2026,
    "monthly_service_price": 2000,
}

# Post category distribution for 30 posts / month
POST_CATEGORIES = [
    {"name": "Service Highlight", "count": 8, "template": "service", "emoji": "🔧"},
    {"name": "Educational Tip", "count": 7, "template": "tip", "emoji": "💡"},
    {"name": "Customer Testimonial", "count": 5, "template": "testimonial", "emoji": "⭐"},
    {"name": "Seasonal / Promotional", "count": 4, "template": "promo", "emoji": "🌟"},
    {"name": "Emergency Service", "count": 3, "template": "service", "emoji": "🚨"},
    {"name": "Company Culture", "count": 3, "template": "tip", "emoji": "👨‍👩‍👦"},
]

# Candidate analysis data for spreadsheet
CANDIDATE_ANALYSIS = {
    "company": "Legacy Mechanical",
    "score": 94,  # out of 100
    "reasoning": (
        "Legacy Mechanical scores 94/100 as an ideal social media automation client. "
        "They have been serving Hamilton County for 25+ years with a 5-star reputation, "
        "yet their Facebook page has only 171 likes — a critical underperformance for a "
        "business of this age and quality. Hamilton County is the fastest-growing region "
        "in Indiana, with Carmel, Fishers, and Noblesville adding thousands of new homeowners "
        "every year. Each of those homeowners needs HVAC and plumbing services. A single "
        "HVAC system replacement averages $5,000–$12,000. With social media automation "
        "generating just 5–8 qualified leads per month, Legacy Mechanical can see 375%+ "
        "ROI on a $2,000/month investment."
    ),
    "selection_criteria": [
        {"criterion": "Established Business (5+ years)", "score": 10, "max": 10, "notes": "25+ years in business"},
        {"criterion": "Revenue Potential (justify $2k/mo)", "score": 10, "max": 10, "notes": "HVAC avg job $500–$12k"},
        {"criterion": "Social Media Gap", "score": 10, "max": 10, "notes": "171 FB likes for 25yr biz is critically low"},
        {"criterion": "Website Quality", "score": 8, "max": 10, "notes": "Functional site, good service pages"},
        {"criterion": "Reputation / Reviews", "score": 10, "max": 10, "notes": "5.0 stars, 67 reviews"},
        {"criterion": "Market Growth (Hamilton County)", "score": 10, "max": 10, "notes": "#1 fastest growing IN county"},
        {"criterion": "Content Richness", "score": 9, "max": 10, "notes": "Rich testimonials, clear services"},
        {"criterion": "B2C Service Business", "score": 10, "max": 10, "notes": "Perfect for social media"},
        {"criterion": "Local Competition on Social", "score": 8, "max": 10, "notes": "Low local HVAC social competition"},
        {"criterion": "Owner Willingness (inferred)", "score": 9, "max": 10, "notes": "Family-owned = pride in growth"},
    ],
    "roi_calculation": {
        "monthly_fee": 2000,
        "avg_hvac_job_value": 3500,
        "avg_plumbing_job_value": 800,
        "projected_leads_month_1_3": 4,
        "projected_leads_month_4_6": 7,
        "projected_leads_month_7_12": 10,
        "projected_close_rate": 0.6,
        "breakeven_jobs_per_month": 1,
        "projected_monthly_revenue_month6": 14700,
        "projected_roi_month6": 635,
    }
}

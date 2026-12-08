import io
import math
import re
from urllib.parse import quote_plus

import requests
import streamlit as st
from fpdf import FPDF


# ============================================================
# PAGE SETUP
# ============================================================

st.set_page_config(
    page_title="ASIAAN Accessible Service Center Search",
    page_icon="♿",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# ============================================================
# REAL ASIAAN ARCGIS LAYER
# Public FeatureServer layer. No ArcGIS token is required here.
# ============================================================

ARCGIS_LAYER_URL = (
    "https://services.arcgis.com/GL0fWlNkwysZaKeV/arcgis/rest/services/"
    "streamlit_mA7Px9ZqL2_feature_layer/FeatureServer/0"
)


# ============================================================
# SERVICE FILTERS
# These are the user-facing labels shown on the accessible page.
# The code below maps them to the real ArcGIS fields by field
# name OR field alias.
# ============================================================

SERVICE_GROUPS = {
    "Home & Community Services": [
        "Home Repair",
        "Transportation",
        "Senior Centers",
        "Home Delivered Meals",
        "Congregate Meals",
        "Adult Day Service",
        "Home Health Services",
    ],
    "Health & Wellness": [
        "Senior Exercise Programs",
        "Dementia Support",
        "Mental Health",
        "Vaccinations",
        "Hospice Care",
        "Health Education Workshops",
    ],
    "Financial & Legal Assistance": [
        "Benefits Counseling",
        "Financial Counseling",
        "Long Term Care Ombudsman",
        "Case Management",
        "Immigration Assistance",
    ],
    "Housing, Care & Social Engagement": [
        "Elderly Housing Resources",
        "Assisted Living",
        "Long Term Care Nursing Homes",
        "Elder Abuse Support",
        "Caregiver Support Services",
        "Cultural Programs",
        "Technology Training",
    ],
}


SERVICE_INFO = {
    "Home Repair":
        "Help related to home repair or maintenance needs.",

    "Transportation":
        "Transportation support or transportation-related services.",

    "Senior Centers":
        "Programs or services offered through senior centers.",

    "Home Delivered Meals":
        "Meals delivered to a person's home.",

    "Congregate Meals":
        "Meals provided in a shared community setting.",

    "Adult Day Service":
        "Daytime programs and support for older adults.",

    "Home Health Services":
        "Health-related services provided in the home.",

    "Senior Exercise Programs":
        "Exercise or physical activity programs for older adults.",

    "Dementia Support":
        "Support for people living with dementia and their caregivers.",

    "Mental Health":
        "Mental health support or related services.",

    "Vaccinations":
        "Vaccination information or services.",

    "Hospice Care":
        "Hospice and end-of-life care support.",

    "Health Education Workshops":
        "Workshops or classes about health topics.",

    "Benefits Counseling":
        "Help understanding or applying for available benefits.",

    "Financial Counseling":
        "Help with financial questions or planning.",

    "Long Term Care Ombudsman":
        "Support related to long-term care rights and concerns.",

    "Case Management":
        "Help coordinating services and support needs.",

    "Immigration Assistance":
        "Help with immigration-related services or resources.",

    "Elderly Housing Resources":
        "Housing information or resources for older adults.",

    "Assisted Living":
        "Assisted-living information or services.",

    "Long Term Care Nursing Homes":
        "Nursing-home or long-term-care information and services.",

    "Elder Abuse Support":
        "Support related to elder abuse, neglect, or exploitation.",

    "Caregiver Support Services":
        "Support and resources for caregivers.",

    "Cultural Programs":
        "Cultural or community programs.",

    "Technology Training":
        "Help learning to use computers, phones, or other technology.",
}


# A few labels have appeared with slightly different wording in
# ASIAAN materials. These alternatives help the page find the
# correct real ArcGIS field without changing the UI label.
SERVICE_FIELD_CANDIDATES = {
    "Home Repair": [
        "Home Repair",
    ],
    "Transportation": [
        "Transportation",
    ],
    "Senior Centers": [
        "Senior Centers",
    ],
    "Home Delivered Meals": [
        "Home Delivered Meals",
    ],
    "Congregate Meals": [
        "Congregate Meals",
    ],
    "Adult Day Service": [
        "Adult Day Service",
        "Adult Day Services",
    ],
    "Home Health Services": [
        "Home Health Services",
    ],
    "Senior Exercise Programs": [
        "Senior Exercise Programs",
    ],
    "Dementia Support": [
        "Dementia Support",
        "Dementia Support Programs",
    ],
    "Mental Health": [
        "Mental Health",
    ],
    "Vaccinations": [
        "Vaccinations",
        "Vaccinations Screening",
        "Vaccination Screening",
    ],
    "Hospice Care": [
        "Hospice Care",
    ],
    "Health Education Workshops": [
        "Health Education Workshops",
    ],
    "Benefits Counseling": [
        "Benefits Counseling",
        "Benefits Counselling",
        "Benefit Counseling",
        "Benefit Counselling",
    ],
    "Financial Counseling": [
        "Financial Counseling",
        "Financial Counselling",
    ],
    "Long Term Care Ombudsman": [
        "Long Term Care Ombudsman",
    ],
    "Case Management": [
        "Case Management",
    ],
    "Immigration Assistance": [
        "Immigration Assistance",
    ],
    "Elderly Housing Resources": [
        "Elderly Housing Resources",
        "Elder Housing Resources",
    ],
    "Assisted Living": [
        "Assisted Living",
    ],
    "Long Term Care Nursing Homes": [
        "Long Term Care Nursing Homes",
        "Long term Care Nursing Homes",
    ],
    "Elder Abuse Support": [
        "Elder Abuse Support",
        "Elder Abuse",
    ],
    "Caregiver Support Services": [
        "Caregiver Support Services",
    ],
    "Cultural Programs": [
        "Cultural Programs",
        "Cultural Programming",
    ],
    "Technology Training": [
        "Technology Training",
    ],
}


# ============================================================
# ACCESSIBLE UI STYLES
# Same layout as the prototype. Colors are only extra visual
# cues; labels and text communicate the same information.
# ============================================================

st.markdown(
    """
    <style>
    .block-container {
        max-width: 1500px;
        padding-top: 1.2rem;
        padding-bottom: 4rem;
    }

    html, body, [class*="css"] {
        font-size: 20px;
    }

    h1 {
        font-size: 2.4rem !important;
        line-height: 1.18 !important;
    }

    h2 {
        font-size: 1.75rem !important;
        line-height: 1.25 !important;
    }

    h3 {
        font-size: 1.35rem !important;
        line-height: 1.3 !important;
    }

    p, li {
        font-size: 1.02rem !important;
        line-height: 1.65 !important;
    }

    [data-testid="stTextInput"] label p,
    [data-testid="stCheckbox"] label p,
    [data-testid="stSelectbox"] label p {
        font-size: 1rem !important;
    }

    [data-testid="stTextInput"] label p,
    [data-testid="stSelectbox"] label p {
        font-weight: 800 !important;
    }

    [data-baseweb="input"] input {
        min-height: 52px;
        font-size: 1rem !important;
    }

    [data-testid="stCheckbox"] label {
        min-height: 44px;
        align-items: center;
    }

    [data-testid="stButton"] button,
    [data-testid="stDownloadButton"] button,
    [data-testid="stLinkButton"] a {
        min-height: 52px;
        font-size: 1rem !important;
        font-weight: 700 !important;
    }

    *:focus-visible {
        outline: 4px solid #2B83D4 !important;
        outline-offset: 3px !important;
    }

    .page-header {
        border-radius: 16px;
        padding: 1.1rem 1.35rem;
        background: linear-gradient(90deg, #0F365E 0%, #174E7F 100%);
        color: white;
        margin-bottom: 1rem;
    }

    .page-header .title {
        font-size: 2rem;
        font-weight: 850;
        margin-bottom: .25rem;
    }

    .page-header .sub {
        font-size: 1rem;
        line-height: 1.5;
    }

    .access-note {
        border-left: 7px solid #2B83D4;
        border-radius: 10px;
        padding: .95rem 1.1rem;
        margin: .7rem 0 1rem 0;
        background: rgba(43,131,212,.09);
        line-height: 1.6;
    }

    .panel-title {
        font-size: 1.3rem;
        font-weight: 850;
        margin-bottom: .5rem;
    }

    .service-help {
        margin: -.15rem 0 .55rem 2rem;
        font-size: .92rem;
        opacity: .82;
        line-height: 1.45;
    }

    .selection-summary {
        border-left: 6px solid #C77D00;
        border-radius: 12px;
        padding: .85rem 1rem;
        margin: .8rem 0;
        background: rgba(199,125,0,.08);
    }

    .results-count {
        border-left: 6px solid #2B8A3E;
        border-radius: 10px;
        padding: .65rem .9rem;
        margin: .6rem 0 .9rem 0;
        background: rgba(43,138,62,.08);
    }

    .result-card {
        border: 1px solid rgba(128,128,128,.35);
        border-top: 6px solid #2B83D4;
        border-radius: 16px;
        padding: 1rem 1.1rem;
        margin: .8rem 0 1.2rem 0;
        background: rgba(128,128,128,.035);
    }

    .result-title {
        font-size: 1.35rem;
        font-weight: 850;
        margin-bottom: .45rem;
    }

    .info-box {
        border: 1px solid rgba(128,128,128,.28);
        border-radius: 10px;
        padding: .75rem .9rem;
        margin: .5rem 0;
    }

    .small-note {
        font-size: .92rem;
        opacity: .78;
        line-height: 1.45;
    }

    @media (max-width: 950px) {
        html, body, [class*="css"] {
            font-size: 18px;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# ARCGIS FIELD / DATA HELPERS
# ============================================================

def normalize(value):
    """Normalize field names and aliases for reliable matching."""
    return re.sub(
        r"[^a-z0-9]",
        "",
        str(value or "").lower(),
    )


def build_field_lookup(fields):
    lookup = {}

    for field in fields:
        raw_name = field.get("name", "")
        alias = field.get("alias", "")

        if raw_name:
            lookup[normalize(raw_name)] = raw_name

        if alias:
            lookup[normalize(alias)] = raw_name

    return lookup


def find_field(fields, candidates):
    lookup = build_field_lookup(fields)

    for candidate in candidates:
        field = lookup.get(normalize(candidate))
        if field:
            return field

    return None


def is_yes(value):
    if isinstance(value, bool):
        return value

    if isinstance(value, (int, float)):
        return value != 0

    return str(value or "").strip().lower() in {
        "yes",
        "y",
        "true",
        "1",
        "available",
        "provided",
        "x",
        "checked",
    }


def parse_languages(value):
    text = str(value or "").strip()

    if not text:
        return []

    # Handles text such as:
    # "Mandarin, Cantonese, Spanish and English"
    text = re.sub(
        r"\s+and\s+",
        ",",
        text,
        flags=re.IGNORECASE,
    )

    parts = re.split(
        r"[,;/|]+",
        text,
    )

    languages = []
    seen = set()

    for part in parts:
        language = part.strip()

        if not language:
            continue

        key = language.lower()

        if key not in seen:
            seen.add(key)
            languages.append(language)

    return languages


@st.cache_data(ttl=300, show_spinner=False)
def load_service_centers():
    """
    Load layer metadata and all records from the real ASIAAN
    FeatureServer layer.
    """

    metadata_response = requests.get(
        ARCGIS_LAYER_URL,
        params={"f": "json"},
        timeout=30,
    )
    metadata_response.raise_for_status()

    metadata = metadata_response.json()

    if "error" in metadata:
        raise RuntimeError(
            metadata["error"].get(
                "message",
                "Unable to read ArcGIS layer metadata.",
            )
        )

    fields = metadata.get("fields", [])

    object_id_field = (
        metadata.get("objectIdField")
        or find_field(
            fields,
            [
                "OBJECTID",
                "Object ID",
                "FID",
            ],
        )
    )

    name_field = find_field(
        fields,
        [
            "Agency_Name",
            "Agency Name",
            "Agency",
            "Organization",
            "Service Center",
            "Name",
        ],
    )

    address_field = find_field(
        fields,
        [
            "Address",
            "Full Address",
        ],
    )

    suite_field = find_field(
        fields,
        [
            "Address_w_suit__",
            "Address with suite/unit",
            "Address with suite / unit",
            "Address with suite",
            "Suite Address",
        ],
    )

    language_field = find_field(
        fields,
        [
            "Languages",
            "Language",
        ],
    )

    phone_field = find_field(
        fields,
        [
            "Phone number",
            "Phone Number",
            "Phone",
            "Telephone",
        ],
    )

    website_field = find_field(
        fields,
        [
            "Website",
            "Web site",
            "URL",
        ],
    )

    if not name_field:
        raise RuntimeError(
            "The service-center name field could not be identified."
        )

    if not address_field:
        raise RuntimeError(
            "The Address field could not be identified."
        )

    service_fields = {}

    for display_name, candidates in SERVICE_FIELD_CANDIDATES.items():
        raw_field = find_field(
            fields,
            candidates,
        )

        if raw_field:
            service_fields[display_name] = raw_field

    max_record_count = int(
        metadata.get("maxRecordCount")
        or 1000
    )

    features = []
    offset = 0

    while True:
        response = requests.get(
            f"{ARCGIS_LAYER_URL}/query",
            params={
                "f": "json",
                "where": "1=1",
                "outFields": "*",
                "returnGeometry": "true",
                "outSR": "4326",
                "resultOffset": offset,
                "resultRecordCount": max_record_count,
            },
            timeout=60,
        )
        response.raise_for_status()

        payload = response.json()

        if "error" in payload:
            raise RuntimeError(
                payload["error"].get(
                    "message",
                    "Unable to query ArcGIS service-center records.",
                )
            )

        batch = payload.get("features", [])

        if not batch:
            break

        features.extend(batch)

        if len(batch) < max_record_count:
            break

        offset += len(batch)

    centers = []

    for fallback_id, feature in enumerate(
        features,
        start=1,
    ):
        attributes = feature.get(
            "attributes",
            {},
        ) or {}

        geometry = feature.get(
            "geometry",
            {},
        ) or {}

        services = []

        for display_name, raw_field in service_fields.items():
            if is_yes(
                attributes.get(raw_field)
            ):
                services.append(
                    display_name
                )

        languages = parse_languages(
            attributes.get(language_field)
            if language_field
            else ""
        )

        center_id = (
            attributes.get(object_id_field)
            if object_id_field
            else fallback_id
        )

        address = str(
            attributes.get(address_field)
            or ""
        ).strip()

        suite_address = str(
            attributes.get(suite_field)
            if suite_field
            else address
        ).strip()

        phone = str(
            attributes.get(phone_field)
            or ""
        ).strip() if phone_field else ""

        website = str(
            attributes.get(website_field)
            or ""
        ).strip() if website_field else ""

        latitude = geometry.get("y")
        longitude = geometry.get("x")

        centers.append(
            {
                "id": center_id,
                "name": str(
                    attributes.get(name_field)
                    or "Unnamed service center"
                ).strip(),
                "address": address,
                "suite": suite_address,
                "phone": phone,
                "website": website,
                "languages": languages,
                "services": services,
                "lat": (
                    float(latitude)
                    if isinstance(
                        latitude,
                        (int, float),
                    )
                    else None
                ),
                "lon": (
                    float(longitude)
                    if isinstance(
                        longitude,
                        (int, float),
                    )
                    else None
                ),
            }
        )

    centers.sort(
        key=lambda item: item["name"].lower()
    )

    return centers


# ============================================================
# LOCATION HELPERS
# ============================================================

@st.cache_data(ttl=86400, show_spinner=False)
def geocode_location(query):
    """
    Convert an address, city, or ZIP into coordinates.
    This is used only when a radius such as 5 miles is selected.
    """

    query = query.strip()

    if not query:
        return None

    response = requests.get(
        "https://nominatim.openstreetmap.org/search",
        params={
            "q": query,
            "format": "jsonv2",
            "limit": 1,
            "countrycodes": "us",
        },
        headers={
            "User-Agent":
                "ASIAAN-Accessible-Service-Center-Search/1.0"
        },
        timeout=20,
    )
    response.raise_for_status()

    matches = response.json()

    if not matches:
        return None

    return {
        "lat": float(
            matches[0]["lat"]
        ),
        "lon": float(
            matches[0]["lon"]
        ),
    }


def haversine_miles(
    lat1,
    lon1,
    lat2,
    lon2,
):
    radius = 3958.7613

    p1 = math.radians(lat1)
    p2 = math.radians(lat2)

    delta_lat = math.radians(
        lat2 - lat1
    )
    delta_lon = math.radians(
        lon2 - lon1
    )

    a = (
        math.sin(
            delta_lat / 2
        ) ** 2
        +
        math.cos(p1)
        * math.cos(p2)
        * math.sin(
            delta_lon / 2
        ) ** 2
    )

    return (
        radius
        * 2
        * math.atan2(
            math.sqrt(a),
            math.sqrt(1 - a),
        )
    )


# ============================================================
# FILTER HELPERS
# ============================================================

def selected_services():
    selected = []

    for services in SERVICE_GROUPS.values():
        for service in services:
            if st.session_state.get(
                f"service::{service}",
                False,
            ):
                selected.append(
                    service
                )

    return selected


def selected_languages(
    available_languages,
):
    return [
        language
        for language in available_languages
        if st.session_state.get(
            f"language::{language}",
            False,
        )
    ]


def matches_keyword(
    center,
    query,
):
    query = query.strip().lower()

    if not query:
        return True

    searchable_text = " ".join(
        [
            center["name"],
            center["address"],
            center["suite"],
            center["phone"],
            " ".join(
                center["languages"]
            ),
            " ".join(
                center["services"]
            ),
        ]
    ).lower()

    return (
        query
        in searchable_text
    )


def matches_services(
    center,
    services,
):
    if not services:
        return True

    available = set(
        center["services"]
    )

    # Same AND behavior explained in the ASIAAN tutorial:
    # multiple selected services must all be available at the center.
    return all(
        service in available
        for service in services
    )


def matches_languages(
    center,
    languages,
):
    if not languages:
        return True

    available = {
        item.lower()
        for item in center["languages"]
    }

    return any(
        language.lower()
        in available
        for language in languages
    )


def clear_filters():
    st.session_state[
        "search_text"
    ] = ""

    st.session_state[
        "location_text"
    ] = ""

    st.session_state[
        "distance"
    ] = "Any distance"

    st.session_state[
        "result_page"
    ] = 1

    for services in SERVICE_GROUPS.values():
        for service in services:
            st.session_state[
                f"service::{service}"
            ] = False

    for key in list(
        st.session_state.keys()
    ):
        if (
            str(key).startswith(
                "language::"
            )
            or str(key).startswith(
                "select::"
            )
        ):
            st.session_state[
                key
            ] = False


# ============================================================
# PDF HELPERS
# ============================================================

def pdf_safe(value):
    """
    Core FPDF fonts use Latin-1.
    Replace unsupported characters instead of failing the download.
    """

    return (
        str(value or "")
        .encode(
            "latin-1",
            "replace",
        )
        .decode(
            "latin-1",
        )
    )


def create_pdf(
    centers,
    title,
):
    pdf = FPDF()

    pdf.set_auto_page_break(
        auto=True,
        margin=15,
    )

    pdf.add_page()

    pdf.set_font(
        "Helvetica",
        "B",
        16,
    )

    pdf.multi_cell(
        0,
        9,
        pdf_safe(title),
    )

    pdf.ln(2)

    pdf.set_font(
        "Helvetica",
        "",
        10,
    )

    pdf.multi_cell(
        0,
        6,
        pdf_safe(
            f"{len(centers)} service center(s)"
        ),
    )

    pdf.ln(4)

    for index, center in enumerate(
        centers,
        start=1,
    ):
        pdf.set_font(
            "Helvetica",
            "B",
            12,
        )

        pdf.multi_cell(
            0,
            7,
            pdf_safe(
                f"{index}. {center['name']}"
            ),
        )

        pdf.set_font(
            "Helvetica",
            "",
            9.5,
        )

        details = [
            (
                "Address",
                center["address"],
            ),
            (
                "Address with suite / unit",
                center["suite"],
            ),
            (
                "Phone",
                center["phone"],
            ),
            (
                "Languages",
                ", ".join(
                    center["languages"]
                ),
            ),
            (
                "Website",
                center["website"],
            ),
            (
                "Services provided",
                ", ".join(
                    center["services"]
                ),
            ),
        ]

        for label, value in details:
            pdf.set_font(
                "Helvetica",
                "B",
                9.5,
            )

            pdf.write(
                6,
                pdf_safe(
                    f"{label}: "
                ),
            )

            pdf.set_font(
                "Helvetica",
                "",
                9.5,
            )

            pdf.multi_cell(
                0,
                6,
                pdf_safe(
                    value or "Not listed"
                ),
            )

        pdf.ln(4)

    return bytes(
        pdf.output()
    )


# ============================================================
# HEADER
# ============================================================

st.markdown(
    """
    <div class="page-header">
      <div class="title">
        ASIAAN Accessible Service Center Search
      </div>
      <div class="sub">
        Find service centers without using the map.
        Search by name or location, choose services
        and languages, then review matching centers
        in a text-based format.
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="access-note">
      <strong>
        Designed for keyboard and screen-reader use:
      </strong>
      service names, explanations, and selection controls
      are kept together so the reading order stays clear.
    </div>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# LOAD REAL DATA
# ============================================================

try:
    with st.spinner(
        "Loading service-center data..."
    ):
        CENTERS = load_service_centers()

except Exception as error:
    st.error(
        "The ASIAAN service-center data could not be loaded."
    )

    st.code(
        str(error)
    )

    st.stop()


ALL_LANGUAGES = sorted(
    {
        language
        for center in CENTERS
        for language in center["languages"]
        if language
    },
    key=str.lower,
)


if "result_page" not in st.session_state:
    st.session_state[
        "result_page"
    ] = 1


# ============================================================
# TWO-COLUMN UI
# ============================================================

filter_column, result_column = st.columns(
    [0.9, 1.6],
    gap="large",
)


# ============================================================
# LEFT: FILTERS
# ============================================================

with filter_column:
    st.markdown(
        '<div class="panel-title">'
        'Filter service centers'
        '</div>',
        unsafe_allow_html=True,
    )

    if st.button(
        "Clear all filters",
        use_container_width=True,
    ):
        clear_filters()
        st.rerun()

    st.markdown(
        "### Search"
    )

    search_text = st.text_input(
        (
            "Search by center name, "
            "address, service, or language"
        ),
        key="search_text",
        placeholder=(
            "Example: Xilin, "
            "transportation, Mandarin"
        ),
    )

    st.markdown(
        "### Location"
    )

    location_text = st.text_input(
        "Enter a city, ZIP code, or address",
        key="location_text",
        placeholder=(
            "Example: Chicago or 60608"
        ),
    )

    distance = st.selectbox(
        "Distance",
        [
            "Any distance",
            "1 mile",
            "5 miles",
            "10 miles",
            "25 miles",
        ],
        key="distance",
    )

    st.markdown(
        "### Services"
    )

    for (
        group_name,
        group_services,
    ) in SERVICE_GROUPS.items():

        with st.expander(
            group_name,
            expanded=(
                group_name
                == "Home & Community Services"
            ),
        ):
            for service in group_services:
                st.checkbox(
                    service,
                    key=(
                        f"service::{service}"
                    ),
                    help=SERVICE_INFO.get(
                        service,
                        "",
                    ),
                )

                st.markdown(
                    f"""
                    <div class="service-help">
                      <strong>
                        About this service:
                      </strong>
                      {SERVICE_INFO.get(service, "")}
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    st.markdown(
        "### Languages"
    )

    with st.expander(
        "Choose languages",
        expanded=False,
    ):
        for language in ALL_LANGUAGES:
            st.checkbox(
                language,
                key=(
                    f"language::{language}"
                ),
            )


# ============================================================
# APPLY FILTERS
# ============================================================

active_services = (
    selected_services()
)

active_languages = (
    selected_languages(
        ALL_LANGUAGES
    )
)

results = [
    center
    for center in CENTERS
    if matches_keyword(
        center,
        search_text,
    )
    and matches_services(
        center,
        active_services,
    )
    and matches_languages(
        center,
        active_languages,
    )
]


location_warning = None


if location_text.strip():

    # When no radius is selected, use normal text matching.
    if distance == "Any distance":

        location_query = (
            location_text
            .strip()
            .lower()
        )

        results = [
            center
            for center in results
            if (
                location_query
                in center["address"].lower()
            )
        ]

    else:
        try:
            location = geocode_location(
                location_text
            )

        except Exception as error:
            location = None

            location_warning = (
                "Location lookup failed. "
                "Please try a city, ZIP code, "
                "or complete address."
            )

        if not location:
            results = []

            if not location_warning:
                location_warning = (
                    "The location could not be found. "
                    "Try a city, ZIP code, "
                    "or complete address."
                )

        else:
            radius_miles = float(
                distance.split()[0]
            )

            radius_results = []

            for center in results:
                if (
                    center["lat"] is None
                    or center["lon"] is None
                ):
                    continue

                miles = haversine_miles(
                    location["lat"],
                    location["lon"],
                    center["lat"],
                    center["lon"],
                )

                if miles <= radius_miles:
                    item = dict(center)

                    item[
                        "distance_miles"
                    ] = miles

                    radius_results.append(
                        item
                    )

            results = sorted(
                radius_results,
                key=lambda item:
                    item.get(
                        "distance_miles",
                        999999,
                    ),
            )


# ============================================================
# RIGHT: RESULTS
# ============================================================

with result_column:

    st.markdown(
        '<div class="panel-title">'
        'Search results'
        '</div>',
        unsafe_allow_html=True,
    )

    summary = []

    if search_text.strip():
        summary.append(
            f'Search: "{search_text.strip()}"'
        )

    if location_text.strip():
        summary.append(
            f'Location: "{location_text.strip()}"'
        )

    if distance != "Any distance":
        summary.append(
            f"Distance: {distance}"
        )

    if active_services:
        summary.append(
            "Services: "
            + ", ".join(
                active_services
            )
        )

    if active_languages:
        summary.append(
            "Languages: "
            + ", ".join(
                active_languages
            )
        )

    if summary:
        st.markdown(
            (
                '<div class="selection-summary">'
                + "<br>".join(summary)
                + "</div>"
            ),
            unsafe_allow_html=True,
        )

    if location_warning:
        st.warning(
            location_warning
        )

    st.markdown(
        (
            '<div class="results-count">'
            f'<strong>{len(results)}</strong> '
            'service center(s) found.'
            '</div>'
        ),
        unsafe_allow_html=True,
    )


    # --------------------------------------------------------
    # PDF DOWNLOADS
    # --------------------------------------------------------

    selected_centers = [
        center
        for center in results
        if st.session_state.get(
            f"select::{center['id']}",
            False,
        )
    ]

    download_all_column, (
        download_selected_column
    ) = st.columns(
        2,
        gap="large",
    )

    with download_all_column:

        all_pdf = (
            create_pdf(
                results,
                "ASIAAN Service Center Results",
            )
            if results
            else b""
        )

        st.download_button(
            label=(
                f"Download all "
                f"({len(results)}) as PDF"
            ),
            data=all_pdf,
            file_name=(
                "asiaan_service_center_results.pdf"
            ),
            mime="application/pdf",
            use_container_width=True,
            disabled=(
                len(results) == 0
            ),
        )

    with download_selected_column:

        selected_pdf = (
            create_pdf(
                selected_centers,
                (
                    "Selected ASIAAN "
                    "Service Centers"
                ),
            )
            if selected_centers
            else b""
        )

        st.download_button(
            label=(
                "Download selected "
                f"({len(selected_centers)}) "
                "as PDF"
            ),
            data=selected_pdf,
            file_name=(
                "asiaan_selected_service_centers.pdf"
            ),
            mime="application/pdf",
            use_container_width=True,
            disabled=(
                len(selected_centers) == 0
            ),
        )


    # --------------------------------------------------------
    # RESULT CARDS + PAGINATION
    # --------------------------------------------------------

    if not results:

        st.info(
            (
                "No service centers match the "
                "current search and filters. "
                "Clear one or more selections "
                "and try again."
            )
        )

    else:

        page_size = 5

        total_pages = max(
            1,
            math.ceil(
                len(results)
                / page_size
            ),
        )

        current_page = min(
            max(
                1,
                int(
                    st.session_state[
                        "result_page"
                    ]
                ),
            ),
            total_pages,
        )

        st.session_state[
            "result_page"
        ] = current_page

        start_index = (
            (current_page - 1)
            * page_size
        )

        end_index = min(
            start_index + page_size,
            len(results),
        )

        page_results = results[
            start_index:end_index
        ]

        st.write(
            (
                f"Showing "
                f"{start_index + 1}-"
                f"{end_index} "
                f"of {len(results)}. "
                f"Page {current_page} "
                f"of {total_pages}."
            )
        )

        for display_index, center in enumerate(
            page_results,
            start=start_index + 1,
        ):

            st.markdown(
                '<div class="result-card">',
                unsafe_allow_html=True,
            )

            st.checkbox(
                (
                    f"Select "
                    f"{center['name']} "
                    f"for download"
                ),
                key=(
                    f"select::{center['id']}"
                ),
            )

            st.markdown(
                (
                    '<div class="result-title">'
                    f"{display_index}. "
                    f'{center["name"]}'
                    '</div>'
                ),
                unsafe_allow_html=True,
            )

            distance_text = ""

            if (
                "distance_miles"
                in center
            ):
                distance_text = (
                    "<br>"
                    '<span class="small-note">'
                    f'Approximately '
                    f'{center["distance_miles"]:.1f} '
                    f'miles from the entered location.'
                    "</span>"
                )

            suite_text = (
                center["suite"]
                if center["suite"]
                else "Not listed"
            )

            st.markdown(
                f"""
                <div class="info-box">
                  <strong>Location</strong><br>
                  {center["address"] or "Not listed"}
                  {distance_text}
                  <br>
                  <span class="small-note">
                    <strong>Address with suite / unit:</strong>
                    {suite_text}
                  </span>
                </div>
                """,
                unsafe_allow_html=True,
            )

            # Directions
            if center["address"]:

                encoded_address = quote_plus(
                    center["address"]
                )

                google_maps_url = (
                    "https://www.google.com/maps/"
                    "search/?api=1&query="
                    + encoded_address
                )

                apple_maps_url = (
                    "https://maps.apple.com/?q="
                    + encoded_address
                )

                google_column, apple_column = st.columns(
                    2,
                    gap="large",
                )

                with google_column:
                    st.link_button(
                        (
                            "Get directions to "
                            f"{center['name']} "
                            "with Google Maps"
                        ),
                        google_maps_url,
                        use_container_width=True,
                    )

                with apple_column:
                    st.link_button(
                        (
                            "Get directions to "
                            f"{center['name']} "
                            "with Apple Maps"
                        ),
                        apple_maps_url,
                        use_container_width=True,
                    )

            # Phone
            if center["phone"]:

                phone_digits = "".join(
                    character
                    for character
                    in center["phone"]
                    if character.isdigit()
                )

                st.markdown(
                    f"""
                    <div class="info-box">
                      <strong>Phone</strong><br>
                      <a href="tel:{phone_digits}">
                        {center["phone"]}
                      </a>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            # Languages
            st.markdown(
                f"""
                <div class="info-box">
                  <strong>Languages</strong><br>
                  {
                    ", ".join(center["languages"])
                    if center["languages"]
                    else "Not listed"
                  }
                </div>
                """,
                unsafe_allow_html=True,
            )

            # Website
            if center["website"]:

                website = center["website"]

                if (
                    not website.startswith(
                        "http://"
                    )
                    and not website.startswith(
                        "https://"
                    )
                ):
                    website = (
                        "https://"
                        + website
                    )

                st.markdown(
                    f"""
                    <div class="info-box">
                      <strong>Website</strong><br>
                      <a href="{website}" target="_blank">
                        Visit {center["name"]} website
                      </a>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            # Services
            st.markdown(
                "### Services provided"
            )

            if center["services"]:

                for service in center["services"]:
                    st.markdown(
                        f"- {service}"
                    )

            else:
                st.write(
                    (
                        "No service information "
                        "is currently listed."
                    )
                )

            st.markdown(
                "</div>",
                unsafe_allow_html=True,
            )


        # Pagination
        previous_column, (
            page_column
        ), next_column = st.columns(
            [1, 1, 1]
        )

        with previous_column:

            if st.button(
                "← Previous",
                disabled=(
                    current_page <= 1
                ),
                use_container_width=True,
            ):
                st.session_state[
                    "result_page"
                ] = (
                    current_page - 1
                )

                st.rerun()

        with page_column:

            st.markdown(
                (
                    "<div style="
                    "'text-align:center; "
                    "padding-top:14px;'>"
                    f"<strong>"
                    f"Page {current_page} "
                    f"of {total_pages}"
                    f"</strong>"
                    "</div>"
                ),
                unsafe_allow_html=True,
            )

        with next_column:

            if st.button(
                "Next →",
                disabled=(
                    current_page
                    >= total_pages
                ),
                use_container_width=True,
            ):
                st.session_state[
                    "result_page"
                ] = (
                    current_page + 1
                )

                st.rerun()


import os
import time
import streamlit as st
import requests
import pandas as pd


def get_backend_url():
    raw = os.getenv(
        "API_URL",
        os.getenv(
            "BACKEND_URL",
            "https://real-estate-backend-7h1x.onrender.com"
        )
    ).strip().rstrip("/")

    if raw.startswith("http://") or raw.startswith("https://"):
        return raw

    if ".onrender.com" in raw or ":" in raw:
        return f"https://{raw}"

    return f"https://{raw}.onrender.com"


API_URL = get_backend_url()

st.set_page_config(
    page_title="Price Prediction",
    page_icon="📈",
    layout="wide"
)



st.title("🏠 Real Estate Price Predictor")

st.markdown(
    "*(Powered by FastAPI Backend & Scikit-Learn ML Pipeline)*"
)


@st.cache_data(ttl=600, show_spinner=False)
def get_options():

    response = requests.get(
        f"{API_URL}/options",
        timeout=(10, 120)
    )

    response.raise_for_status()

    return response.json()


try:
    with st.spinner("Connecting to FastAPI backend..."):

        options = get_options()

except requests.exceptions.Timeout:

    st.error(
        "⏳ Backend response timed out. "
        "The Render server may be waking up. Please refresh the page."
    )

    st.info(f"Backend URL: {API_URL}")
    st.stop()

except requests.exceptions.ConnectionError as e:

    st.error("⚠️ Could not connect to FastAPI backend.")

    st.code(str(e))
    st.info(f"Backend URL: {API_URL}")
    st.stop()

except requests.exceptions.HTTPError as e:

    st.error(f"⚠️ Backend returned an HTTP error: {e}")

    st.info(f"Backend URL: {API_URL}")
    st.stop()

except Exception as e:

    st.error(f"Unexpected backend error: {str(e)}")
    st.stop()



st.header("Enter Property Inputs")

col1, col2 = st.columns(2)

with col1:

    property_type = st.selectbox(
        "Property Type",
        options.get("property_types", ["flat", "house"])
    )

    sector = st.selectbox(
        "Sector",
        options.get("sectors", [])
    )

    bedrooms = float(
        st.selectbox(
            "Number of Bedrooms",
            options.get("bedrooms", [1.0, 2.0, 3.0, 4.0, 5.0])
        )
    )

    bathrooms = float(
        st.selectbox(
            "Number of Bathrooms",
            options.get("bathrooms", [1.0, 2.0, 3.0, 4.0])
        )
    )

    balcony = st.selectbox(
        "Number of Balconies",
        options.get("balconies", ["0", "1", "2", "3", "3+"])
    )

    property_age = st.selectbox(
        "Property Age",
        options.get("age_possessions", [])
    )


with col2:

    built_up_area = float(
        st.number_input(
            "Built-up Area in sqft",
            min_value=10.0,
            value=1500.0,
            step=50.0
        )
    )

    servant_room = float(
        st.selectbox(
            "Servant Room",
            [0.0, 1.0],
            format_func=lambda x: "Yes" if x == 1.0 else "No"
        )
    )

    store_room = float(
        st.selectbox(
            "Store Room",
            [0.0, 1.0],
            format_func=lambda x: "Yes" if x == 1.0 else "No"
        )
    )

    furnishing_type = st.selectbox(
        "Furnishing Type",
        options.get("furnishing_types", [])
    )

    luxury_category = st.selectbox(
        "Luxury Category",
        options.get("luxury_categories", [])
    )

    floor_category = st.selectbox(
        "Floor Category",
        options.get("floor_categories", [])
    )



def format_property_details(payload: dict) -> pd.DataFrame:

    bed_count = int(payload["bedRoom"])
    bath_count = int(payload["bathroom"])

    details = [

        {
            "Property Attribute": "Property Type",
            "Details": str(payload["property_type"]).capitalize()
        },

        {
            "Property Attribute": "Sector",
            "Details": str(payload["sector"]).title()
        },

        {
            "Property Attribute": "Bedrooms",
            "Details": f"{bed_count} Bedroom"
            if bed_count == 1 else f"{bed_count} Bedrooms"
        },

        {
            "Property Attribute": "Bathrooms",
            "Details": f"{bath_count} Bathroom"
            if bath_count == 1 else f"{bath_count} Bathrooms"
        },

        {
            "Property Attribute": "Balcony",
            "Details": str(payload["balcony"])
        },

        {
            "Property Attribute": "Property Age",
            "Details": str(payload["agePossession"]).title()
        },

        {
            "Property Attribute": "Built-up Area",
            "Details": f"{payload['built_up_area']:,.0f} sq.ft"
        },

        {
            "Property Attribute": "Servant Room",
            "Details": "Available"
            if payload["servant_room"] == 1.0 else "Not Available"
        },

        {
            "Property Attribute": "Store Room",
            "Details": "Available"
            if payload["store_room"] == 1.0 else "Not Available"
        },

        {
            "Property Attribute": "Furnishing Type",
            "Details": str(payload["furnishing_type"]).title()
        },

        {
            "Property Attribute": "Luxury Category",
            "Details": str(payload["luxury_category"]).title()
        },

        {
            "Property Attribute": "Floor Category",
            "Details": str(payload["floor_category"]).title()
        }
    ]

    return pd.DataFrame(details)


if st.button(
    "Predict Price",
    type="primary",
    use_container_width=True
):

    payload = {

        "property_type": property_type,
        "sector": sector,
        "bedRoom": bedrooms,
        "bathroom": bathrooms,
        "balcony": balcony,
        "agePossession": property_age,
        "built_up_area": built_up_area,
        "servant_room": servant_room,
        "store_room": store_room,
        "furnishing_type": furnishing_type,
        "luxury_category": luxury_category,
        "floor_category": floor_category

    }

    with st.spinner(
        "Requesting price prediction from FastAPI backend..."
    ):

        try:

            res = requests.post(
                f"{API_URL}/predict",
                json=payload,
                timeout=(10, 120)
            )

            if res.status_code == 200:

                result = res.json()

                low = result["price_range_low_cr"]
                high = result["price_range_high_cr"]
                base = result["predicted_price_cr"]

                st.divider()

                st.subheader(
                    "🎯 Property Price Prediction Results"
                )

                # Estimated Price Range

                st.info(
                    f"📊 **Estimated Price Range:** "
                    f"₹ {low:.2f} Cr – ₹ {high:.2f} Cr"
                )

                # Predicted Base Price

                st.metric(
                    label="Predicted Base Price",
                    value=f"₹ {base:.2f} Cr",
                    delta="Estimated Valuation"
                )

                st.markdown("<br>", unsafe_allow_html=True)

                # Property Details

                st.subheader("📋 PROPERTY DETAILS")

                details_df = format_property_details(payload)

                st.dataframe(
                    details_df,
                    use_container_width=True,
                    hide_index=True
                )

                # Developer Debug

                with st.expander(
                    "🛠️ View API Payload & Response (Developer Debug)"
                ):

                    st.json({
                        "endpoint": f"{API_URL}/predict",
                        "request_payload": payload,
                        "fastapi_response": result
                    })

            else:

                try:
                    error_data = res.json()
                    error_message = error_data.get(
                        "message",
                        error_data.get("detail", res.text)
                    )
                except ValueError:
                    error_message = res.text

                st.error(
                    f"❌ API Error ({res.status_code}): "
                    f"{error_message}"
                )

        except requests.exceptions.Timeout:

            st.error(
                "⏳ Prediction request timed out. "
                "Please try again after the backend is ready."
            )

        except requests.exceptions.ConnectionError as e:

            st.error("❌ Could not connect to FastAPI backend.")

            st.code(str(e))

        except Exception as e:

            st.error(
                f"❌ Prediction failed: {str(e)}"
            )

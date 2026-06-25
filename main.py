import streamlit as st
import pandas as pd
import requests
import re
from io import BytesIO
from PIL import Image

st.set_page_config(
    page_title='GFG Campus Body GCECT Certificates',
    page_icon='assets/favicon.png',
    layout='wide'
)

st.title("🏆 GFG Campus Body GCECT Certificate")
st.markdown("---")


@st.cache_data
def load_certificate_data():
    try:
        df = pd.read_csv("certificates.csv")
        return df
    except Exception:
        return pd.DataFrame()


def convert_drive_link_to_direct(drive_link):
    try:
        patterns = [
            r"/file/d/([a-zA-Z0-9-_]+)",
            r"id=([a-zA-Z0-9-_]+)",
            r"/d/([a-zA-Z0-9-_]+)",
        ]

        file_id = None
        for pattern in patterns:
            match = re.search(pattern, drive_link)
            if match:
                file_id = match.group(1)
                break

        if file_id:
            direct_link = f"https://drive.google.com/uc?export=download&id={file_id}"
            return direct_link, file_id
        else:
            return None, None

    except Exception:
        return None, None


@st.cache_data
def download_image_from_drive(drive_link):
    try:
        direct_link, file_id = convert_drive_link_to_direct(drive_link)
        if not direct_link:
            return None

        response = requests.get(direct_link, allow_redirects=True)

        if (
            response.status_code != 200
            or "content-type" in response.headers
            and "text/html" in response.headers["content-type"]
        ):
            direct_link = (
                f"https://drive.google.com/uc?export=download&id={file_id}&confirm=1"
            )
            response = requests.get(direct_link, allow_redirects=True)

        if response.status_code == 200:
            return response.content
        else:
            return None

    except Exception:
        return None


def display_image_preview(image_content):
    with st.spinner("Loading certificate preview..."):
        try:
            image = Image.open(BytesIO(image_content))
            st.image(image, width="stretch")
        except Exception as e:
            st.error(f"Error displaying image: {str(e)}")


def main():
    df = load_certificate_data()

    if df.empty:
        st.error("No certificate data found. Please check your data file.")
        return

    col1, col2 = st.columns([1, 2])

    with col1:
        st.subheader("📋 Participants")

        names = df["Name"].tolist()
        name_map = {name.title(): name for name in names}
        display_names = ["Select your name..."] + sorted(name_map.keys())

        selected_display = st.selectbox(
            "Choose your name from the list:",
            options=display_names,
            index=0,
            help="Select your name to view and download your certificate",
        )

        selected_name = name_map.get(selected_display) if selected_display != "Select your name..." else None

        if selected_name:
            drive_link = df[df["Name"] == selected_name]["Drive_Link"].iloc[0]

            st.success("✅ Certificate found!")
            st.info(f"**Selected:** {selected_name}")

            if st.button("📩 Get Certificate", type="primary"):
                with st.spinner("Downloading certificate..."):
                    image_content = download_image_from_drive(drive_link)

                    if image_content:
                        st.session_state["image_content"] = image_content
                        st.session_state["selected_name"] = selected_name
                        st.success("✅ Certificate downloaded successfully!")
                        st.rerun()
                    else:
                        st.error("Failed to download certificate.")
        else:
            if selected_display != "Select your name...":
                st.error("Name not found")
            st.info("👆 Please select your name from the dropdown first")

    with col2:
        st.subheader("📄 Certificate Preview")

        if (
            "image_content" in st.session_state
            and "selected_name" in st.session_state
            and st.session_state.get("selected_name") == selected_name
        ):
            display_image_preview(st.session_state["image_content"])

            col1, col2, col3 = st.columns([1, 1, 1])
            with col2:
                st.download_button(
                    label="📥 Download Certificate as Image",
                    data=st.session_state["image_content"],
                    file_name=f"{st.session_state['selected_name'].replace(' ', '_')}_Certificate.jpg",
                    mime="image/jpeg",
                    type="primary",
                )
        else:
            st.markdown(
                """
            <div style="
                border: 2px dashed #ccc;
                border-radius: 10px;
                padding: 80px 20px;
                text-align: center;
                background: #f8f9fa;
                margin: 20px 0;
            ">
                <h3 style="color: #666; margin-bottom: 10px;">🏆 Certificate Preview</h3>
                <p style="color: #888; margin: 0;">Select your name and download to preview your certificate here</p>
            </div>
            """,
                unsafe_allow_html=True,
            )


if __name__ == "__main__":
    main()

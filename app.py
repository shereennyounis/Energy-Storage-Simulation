import streamlit as st

from config import validate_config
from Simulation import run_simulation
from UI import (
    apply_custom_css,
    render_header,
    render_inputs,
    render_results,
)

st.set_page_config(
    page_title="Energy Storage Simulation",
    page_icon="🔋",
    layout="wide"
)

apply_custom_css()
render_header()

config = render_inputs()

st.markdown("---")
run_button = st.button("▶ RUN ENERGY STORAGE SIMULATION", width="stretch")

if run_button:
    errors = validate_config(config)

    if errors:
        st.error("Please correct the following input errors:")
        for error in errors:
            st.write("•", error)
    else:
        try:
            results, summary, validation = run_simulation(config)

            st.session_state["results"] = results
            st.session_state["summary"] = summary
            st.session_state["validation"] = validation
            st.session_state["config"] = config

            st.success("Simulation completed successfully!")
        except Exception as e:
            st.error(f"Simulation Error: {e}")

if "results" in st.session_state:
    render_results(
        results=st.session_state["results"],
        summary=st.session_state["summary"],
        validation=st.session_state["validation"],
        config=st.session_state["config"],
    )
else:
    st.info(
        "Enter the simulation parameters above, "
        "then click RUN ENERGY STORAGE SIMULATION."
    )
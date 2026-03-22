import streamlit as st
import json
import streamlit.components.v1 as components

# Set up the page config
st.set_page_config(
    page_title="Stock Search Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Apply some custom CSS for a darker financial dashboard aesthetic
st.markdown("""
<style>
    /* Main background */
    .stApp {
        background-color: #0E1117;
        color: #F8F9FA !important;
    }
    /* High-contrast explicit text enforcement globally */
    div.stMarkdown p, h1, h2, h3, h4, h5, h6, li, span {
        color: #F8F9FA !important;
    }
    /* Muted but readable captions */
    div[data-testid="stCaptionContainer"] p, .stCaption p {
        color: #CED4DA !important; 
    }
    /* Metric cards styling */
    div[data-testid="metric-container"] {
        background-color: #1E2129;
        border: 1px solid #2B2F3A;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.3);
    }
    [data-testid="stMetricValue"],
    [data-testid="stMetricValue"] > div,
    [data-testid="stMetricValue"] span {
        color: #FFFFFF !important;
    }
    [data-testid="stMetricLabel"],
    [data-testid="stMetricLabel"] > div,
    [data-testid="stMetricLabel"] p,
    [data-testid="stMetricLabel"] span,
    [data-testid="stMetricLabel"] label {
        color: #FFFFFF !important;
    }
    /* Force high-contrast text inside info / warning / error / success boxes */
    div[data-testid="stAlert"] p,
    div[data-testid="stAlert"] span,
    div[data-testid="stAlert"] a,
    .stAlert p, .stAlert span {
        color: #F8F9FA !important;
    }
    /* Link styling */
    a {
        color: #00F0FF !important;
    }
</style>
""", unsafe_allow_html=True)

from components.search import render_search
from components.dashboard import render_dashboard
from components.detail_view import render_detail_view

def main():
    st.title("📈 Stock Search Web App")
    st.markdown("Search for an S&P 500 component or view the main tracking dashboard.")
    
    # Session state for tracking the selected stock
    if 'selected_ticker' not in st.session_state:
        st.session_state.selected_ticker = None
    if 'search_key_suffix' not in st.session_state:
        st.session_state.search_key_suffix = 0

    def force_clear():
        st.session_state.search_key_suffix += 1
        st.session_state.selected_ticker = None

    # Render search bar
    search_ticker = render_search()
    
    # Check if a search was triggered or explicitly cleared
    if search_ticker != st.session_state.selected_ticker:
        st.session_state.selected_ticker = search_ticker if search_ticker else None
        st.rerun()

    st.divider()

    # Main content display logic
    if st.session_state.selected_ticker:
        # Show detail view
        action = render_detail_view(st.session_state.selected_ticker)
        if action == "BACK":
            st.session_state.selected_ticker = None
            st.rerun()
    else:
        # Default dashboard view
        render_dashboard()
        
    # Hidden mechanics to process the Escape hotkey without polluting the UI
    st.button("HiddenClear", on_click=force_clear, key="hidden_clear_btn")
    
    components.html(
        """
        <script>
        const doc = window.parent.document;
        const triggerClear = () => {
            const btns = Array.from(doc.querySelectorAll('button'));
            const clearBtn = btns.find(b => b.innerText === 'HiddenClear');
            if (clearBtn) clearBtn.click();
        };
        const handleEsc = (e) => {
            if (e.key === 'Escape') triggerClear();
        };
        // Global listener
        doc.addEventListener('keydown', handleEsc);
        
        // Hide the dummy clear button visually and attach listeners to dynamically loaded component iframes
        setInterval(() => {
            const btns = Array.from(doc.querySelectorAll('button'));
            const clearBtn = btns.find(b => b.innerText === 'HiddenClear');
            if (clearBtn && clearBtn.parentElement) {
                clearBtn.parentElement.style.display = 'none';
            }
            
            doc.querySelectorAll('iframe').forEach(iframe => {
                try {
                    const idoc = iframe.contentDocument || iframe.contentWindow.document;
                    if (idoc && !iframe.dataset.escBound) {
                        idoc.addEventListener('keydown', handleEsc);
                        iframe.dataset.escBound = 'true';
                    }
                } catch(err) {}
            });
        }, 500);
        </script>
        """,
        height=0,
        width=0,
    )

if __name__ == "__main__":
    main()

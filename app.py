"""
Polyglot PDF Diff - Multilingual PDF Comparison Tool
A Streamlit application for comparing PDF documents in 50+ languages with OCR support.
"""

import streamlit as st
import os
import tempfile
import time
from typing import Dict, List, Optional, Tuple
import threading
import asyncio

# Import custom modules
from language_config import LANGUAGE_PACKS, get_supported_languages, is_rtl_language
from language_detector import language_detector
from ocr_processor import ocr_processor
from pdf_handler import pdf_handler
from comparison_engine import comparison_engine
from cache_manager import cache_manager
from openrouter_client import openrouter_client

# Page configuration
st.set_page_config(
    page_title="Polyglot PDF Diff",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better multilingual support and mobile responsiveness
st.markdown("""
<style>
    /* Mobile viewport optimization */
    @media (max-width: 768px) {
        .main .block-container {
            padding-left: 1rem;
            padding-right: 1rem;
        }
    }
    
    /* Language-specific font loading */
    @import url('https://fonts.googleapis.com/css2?family=Noto+Sans:wght@300;400;500;600&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+Arabic:wght@300;400;500;600&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+Devanagari:wght@300;400;500;600&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+Bengali:wght@300;400;500;600&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+Tamil:wght@300;400;500;600&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+Thai:wght@300;400;500;600&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@300;400;500;600&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@300;400;500;600&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@300;400;500;600&display=swap');
    
    /* RTL support */
    .rtl-text {
        direction: rtl;
        text-align: right;
        unicode-bidi: embed;
    }
    
    /* Language-specific text styling */
    .arabic-text {
        font-family: 'Noto Sans Arabic', 'Arial Unicode MS', serif;
        direction: rtl;
        text-align: right;
    }
    
    .hindi-text {
        font-family: 'Noto Sans Devanagari', 'Arial Unicode MS', serif;
    }
    
    .chinese-text {
        font-family: 'Noto Sans SC', 'SimSun', serif;
    }
    
    .japanese-text {
        font-family: 'Noto Sans JP', 'Yu Gothic', serif;
    }
    
    .korean-text {
        font-family: 'Noto Sans KR', 'Malgun Gothic', serif;
    }
    
    /* Comparison result styling */
    .comparison-container {
        border: 1px solid #ddd;
        border-radius: 5px;
        padding: 10px;
        margin: 10px 0;
    }
    
    /* Progress indicator */
    .progress-container {
        background-color: #f0f2f6;
        border-radius: 10px;
        padding: 20px;
        margin: 10px 0;
        text-align: center;
    }
    
    /* Error message styling */
    .error-message {
        background-color: #ffebee;
        color: #c62828;
        padding: 15px;
        border-radius: 5px;
        border-left: 4px solid #c62828;
        margin: 10px 0;
    }
    
    /* Success message styling */
    .success-message {
        background-color: #e8f5e8;
        color: #2e7d32;
        padding: 15px;
        border-radius: 5px;
        border-left: 4px solid #2e7d32;
        margin: 10px 0;
    }
</style>
""", unsafe_allow_html=True)

def initialize_session_state():
    """Initialize session state variables."""
    if 'pdf1_processed' not in st.session_state:
        st.session_state.pdf1_processed = False
    if 'pdf2_processed' not in st.session_state:
        st.session_state.pdf2_processed = False
    if 'comparison_results' not in st.session_state:
        st.session_state.comparison_results = None
    if 'processing_status' not in st.session_state:
        st.session_state.processing_status = ""
    if 'selected_language' not in st.session_state:
        st.session_state.selected_language = "auto"
    if 'pdf1_data' not in st.session_state:
        st.session_state.pdf1_data = None
    if 'pdf2_data' not in st.session_state:
        st.session_state.pdf2_data = None
    if 'detected_languages' not in st.session_state:
        st.session_state.detected_languages = []
    if 'enable_multi_language' not in st.session_state:
        st.session_state.enable_multi_language = True
    if 'ai_analysis_results' not in st.session_state:
        st.session_state.ai_analysis_results = None
    if 'openrouter_api_key' not in st.session_state:
        st.session_state.openrouter_api_key = ""

def create_header():
    """Create the application header."""
    st.markdown("""
    # 🌍 Polyglot PDF Diff
    ### Compare PDF documents in 50+ languages with advanced OCR
    
    **Supported Features:**
    - 🔤 **50+ Languages** including Arabic, Hindi, Chinese, Japanese, Korean
    - 🔄 **RTL Support** for Arabic, Persian, Hebrew, Urdu
    - 🇮🇳 **Indic Scripts** for Hindi, Bengali, Tamil, Telugu, and more
    - 🚀 **Auto-Detection** with FastText and character analysis
    - 📊 **Smart Caching** for improved performance
    - 📱 **Mobile Optimized** interface
    """)

def create_sidebar():
    """Create the sidebar with language selection and settings."""
    with st.sidebar:
        st.header("🔧 Settings")
        
        # Language Selection
        st.subheader("🌐 Language Selection")
        
        # Multi-language detection option
        enable_multi_lang = st.checkbox(
            "🌍 Enable Multi-Language Detection",
            value=st.session_state.enable_multi_language,
            help="Detect and handle documents with multiple languages (e.g., Arabic + English)"
        )
        st.session_state.enable_multi_language = enable_multi_lang
        
        if not enable_multi_lang:
            # Single language selection
            language_options = ["auto"] + [f"{flag} {name} ({code})" 
                                         for code, name, flag in get_supported_languages()]
            
            selected_option = st.selectbox(
                "Select Document Language",
                options=language_options,
                index=0,
                help="Choose 'auto' for automatic detection or select a specific language"
            )
            
            if selected_option == "auto":
                st.session_state.selected_language = "auto"
            else:
                # Extract language code from selection
                st.session_state.selected_language = selected_option.split("(")[-1].rstrip(")")
            
            st.info(f"🔍 **Current Language:** {st.session_state.selected_language}")
        else:
            st.session_state.selected_language = "multi"
            st.info("🌍 **Multi-language detection enabled** - will automatically detect all languages in documents")
            
            # Show detected languages if available
            if st.session_state.detected_languages:
                lang_names = []
                for lang_code, confidence in st.session_state.detected_languages:
                    lang_info = LANGUAGE_PACKS.get(lang_code, {})
                    lang_name = f"{lang_info.get('flag', '🌐')} {lang_info.get('name', lang_code)} ({confidence:.1%})"
                    lang_names.append(lang_name)
                st.success(f"**Detected Languages:** {', '.join(lang_names)}")
        
        # Advanced Settings
        st.subheader("⚙️ Advanced Settings")
        
        ocr_quality = st.selectbox(
            "OCR Quality",
            options=["Standard", "High", "Maximum"],
            index=0,
            help="Higher quality takes longer but gives better results"
        )
        
        enable_caching = st.checkbox(
            "Enable Caching",
            value=True,
            help="Cache OCR results for faster subsequent processing"
        )
        
        # Cache Statistics
        if enable_caching:
            if st.button("📊 View Cache Stats"):
                stats = cache_manager.get_cache_statistics()
                st.json(stats)
            
            if st.button("🗑️ Clear Cache"):
                cache_manager.clear_all_cache()
                st.success("Cache cleared successfully!")
                st.rerun()
        
        # AI Analysis Settings
        st.subheader("🤖 AI Analysis")
        
        api_key = st.text_input(
            "OpenRouter API Key",
            value=st.session_state.openrouter_api_key,
            type="password",
            help="Enter your OpenRouter API key for AI-powered document analysis"
        )
        
        if api_key != st.session_state.openrouter_api_key:
            st.session_state.openrouter_api_key = api_key
            openrouter_client.set_api_key(api_key)
        
        if openrouter_client.is_configured():
            st.success("✅ AI Analysis Ready")
            
            # Model selection
            models = openrouter_client.get_available_models()
            model_options = [f"{model['name']} ({model['cost']} cost)" for model in models]
            selected_model_display = st.selectbox(
                "AI Model",
                options=model_options,
                index=0,
                help="Choose the AI model for document analysis"
            )
            
            # Store the actual model ID
            selected_model_idx = model_options.index(selected_model_display)
            st.session_state.selected_ai_model = models[selected_model_idx]['id']
            
        else:
            st.warning("⚠️ Enter API key to enable AI analysis")
            st.info("💡 Get your API key from [OpenRouter.ai](https://openrouter.ai)")
        
        # Processing Status
        if st.session_state.processing_status:
            st.subheader("⏳ Status")
            st.info(st.session_state.processing_status)

def handle_file_upload():
    """Handle PDF file uploads."""
    st.header("📁 Upload PDF Documents")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📄 Document 1")
        pdf1_file = st.file_uploader(
            "Choose first PDF",
            type=['pdf'],
            key="pdf1_uploader"
        )
        
        if pdf1_file:
            st.success(f"✅ {pdf1_file.name} ({pdf1_file.size:,} bytes)")
            
            # Save uploaded file
            if not st.session_state.pdf1_processed:
                try:
                    pdf1_path = pdf_handler.save_uploaded_file(pdf1_file, f"doc1_{pdf1_file.name}")
                    
                    # Validate PDF
                    if pdf_handler.validate_pdf(pdf1_path):
                        st.session_state.pdf1_data = {
                            'file': pdf1_file,
                            'path': pdf1_path,
                            'name': pdf1_file.name
                        }
                        st.info("📋 PDF 1 ready for processing")
                    else:
                        st.error("❌ Invalid PDF file")
                        
                except Exception as e:
                    st.error(f"❌ Error handling PDF 1: {str(e)}")
    
    with col2:
        st.subheader("📄 Document 2")
        pdf2_file = st.file_uploader(
            "Choose second PDF",
            type=['pdf'],
            key="pdf2_uploader"
        )
        
        if pdf2_file:
            st.success(f"✅ {pdf2_file.name} ({pdf2_file.size:,} bytes)")
            
            # Save uploaded file
            if not st.session_state.pdf2_processed:
                try:
                    pdf2_path = pdf_handler.save_uploaded_file(pdf2_file, f"doc2_{pdf2_file.name}")
                    
                    # Validate PDF
                    if pdf_handler.validate_pdf(pdf2_path):
                        st.session_state.pdf2_data = {
                            'file': pdf2_file,
                            'path': pdf2_path,
                            'name': pdf2_file.name
                        }
                        st.info("📋 PDF 2 ready for processing")
                    else:
                        st.error("❌ Invalid PDF file")
                        
                except Exception as e:
                    st.error(f"❌ Error handling PDF 2: {str(e)}")
    
    return st.session_state.pdf1_data, st.session_state.pdf2_data

def process_pdf_with_ocr(pdf_data: Dict, language: str, doc_name: str) -> List[Dict]:
    """Process a single PDF with OCR."""
    try:
        pdf_path = pdf_data['path']
        
        # Generate PDF hash for caching
        pdf_hash = pdf_handler.get_pdf_hash(pdf_path)
        
        # Check cache first
        cached_results = cache_manager.get_cached_ocr_results(pdf_hash, language)
        if cached_results:
            st.info(f"📦 Using cached OCR results for {doc_name}")
            return cached_results
        
        # Update status
        st.session_state.processing_status = f"🔍 Processing {doc_name} with OCR..."
        
        # Check if PDF is text-based or needs OCR
        is_text_based = pdf_handler.is_text_based_pdf(pdf_path)
        
        if is_text_based and language != "auto":
            # Try text extraction first for text-based PDFs
            st.info(f"📝 Extracting text from {doc_name} (text-based PDF)")
            text_results = pdf_handler.extract_text_with_pdfplumber(pdf_path)
            
            # Add language information to results
            for result in text_results:
                result['language'] = language
                result['is_rtl'] = is_rtl_language(language)
                result['confidence'] = 1.0  # High confidence for text extraction
            
            # Cache results
            cache_manager.cache_ocr_results(pdf_hash, language, text_results)
            return text_results
        
        else:
            # Use OCR for image-based PDFs or when auto-detection is needed
            st.info(f"🔍 Performing OCR on {doc_name}")
            
            # Detect language if auto mode
            detected_language = language
            if language == "auto":
                # Quick text extraction for language detection
                sample_text = ""
                try:
                    sample_pages = pdf_handler.extract_text_with_pdfplumber(pdf_path)
                    sample_text = " ".join([page.get('text', '')[:500] for page in sample_pages[:3]])
                except:
                    pass
                
                if sample_text.strip():
                    detected_lang, confidence = language_detector.detect_language(sample_text)
                    if confidence > 0.7:
                        detected_language = detected_lang
                        st.info(f"🎯 Detected language: {LANGUAGE_PACKS.get(detected_language, {}).get('name', detected_language)} ({confidence:.2%} confidence)")
                    else:
                        detected_language = "en"
                        st.warning("⚠️ Language auto-detection uncertain, using English")
                else:
                    detected_language = "en"
                    st.info("🔤 No text found for auto-detection, using English")
            
            # Perform OCR
            ocr_results = ocr_processor.extract_text_from_pdf(pdf_path, detected_language)
            
            # Cache results
            cache_manager.cache_ocr_results(pdf_hash, detected_language, ocr_results)
            
            return ocr_results
    
    except Exception as e:
        st.error(f"❌ Error processing {doc_name}: {str(e)}")
        return []

def display_processing_progress(pdf1_data: Dict, pdf2_data: Dict):
    """Display processing progress and handle OCR."""
    if not pdf1_data or not pdf2_data:
        return None, None
    
    # Process both PDFs
    st.header("⚡ Processing Documents")
    
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    # Process PDF 1
    status_text.text("🔍 Processing Document 1...")
    progress_bar.progress(25)
    
    pdf1_results = process_pdf_with_ocr(pdf1_data, st.session_state.selected_language, "Document 1")
    
    if not pdf1_results:
        st.error("❌ Failed to process Document 1")
        return None, None
    
    progress_bar.progress(50)
    status_text.text("🔍 Processing Document 2...")
    
    # Process PDF 2
    pdf2_results = process_pdf_with_ocr(pdf2_data, st.session_state.selected_language, "Document 2")
    
    if not pdf2_results:
        st.error("❌ Failed to process Document 2")
        return None, None
    
    progress_bar.progress(75)
    status_text.text("🔍 Comparing documents...")
    
    # Perform comparison
    comparison_results = comparison_engine.compare_documents(pdf1_results, pdf2_results)
    
    progress_bar.progress(100)
    status_text.text("✅ Processing complete!")
    
    # Store results in session state
    st.session_state.comparison_results = comparison_results
    st.session_state.pdf1_results = pdf1_results  # Store PDF1 results for AI analysis
    st.session_state.pdf2_results = pdf2_results  # Store PDF2 results for AI analysis
    st.session_state.pdf1_processed = True
    st.session_state.pdf2_processed = True
    st.session_state.processing_status = ""
    
    time.sleep(1)  # Brief pause to show completion
    progress_bar.empty()
    status_text.empty()
    
    return pdf1_results, pdf2_results

def display_comparison_results():
    """Display the comparison results."""
    if not st.session_state.comparison_results:
        return
    
    results = st.session_state.comparison_results
    
    st.header("📊 Comparison Results")
    
    # Summary Section
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Total Differences",
            results['summary']['total_differences'],
            delta=None
        )
    
    with col2:
        st.metric(
            "Added Text",
            results['summary']['added_text'],
            delta=results['summary']['added_text'] if results['summary']['added_text'] > 0 else None
        )
    
    with col3:
        st.metric(
            "Deleted Text",
            results['summary']['deleted_text'],
            delta=-results['summary']['deleted_text'] if results['summary']['deleted_text'] > 0 else None
        )
    
    with col4:
        st.metric(
            "Identical Pages",
            results['summary']['identical_pages'],
            delta=None
        )
    
    # Page-by-Page Comparison
    st.subheader("📄 Page-by-Page Comparison")
    
    # Filter options
    col1, col2 = st.columns(2)
    
    with col1:
        show_only_changes = st.checkbox(
            "Show only pages with changes",
            value=True
        )
    
    with col2:
        export_format = st.selectbox(
            "Export Format",
            options=["HTML", "Text", "JSON"],
            index=0
        )
    
    # Export button
    if st.button("📤 Export Results"):
        export_data = comparison_engine.export_comparison_results(
            results, 
            export_format.lower()
        )
        
        st.download_button(
            label=f"Download {export_format} Report",
            data=export_data,
            file_name=f"comparison_results.{export_format.lower()}",
            mime="text/html" if export_format == "HTML" else "text/plain"
        )
    
    # Display page comparisons
    for page_comparison in results['page_comparisons']:
        page_num = page_comparison['page']
        has_changes = page_comparison.get('has_changes', False)
        
        if show_only_changes and not has_changes:
            continue
        
        with st.expander(
            f"📄 Page {page_num} {'🔴 (Changes Found)' if has_changes else '✅ (Identical)'}",
            expanded=has_changes
        ):
            if has_changes:
                # Show similarity ratio
                similarity = page_comparison.get('similarity_ratio', 0)
                st.info(f"📈 Similarity: {similarity:.2%}")
                
                # Show differences summary
                differences = page_comparison.get('differences', {})
                
                if differences.get('added'):
                    st.success(f"➕ **Added text ({len(differences['added'])} items):**")
                    for added in differences['added'][:5]:  # Show first 5
                        st.write(f"+ {added}")
                
                if differences.get('deleted'):
                    st.error(f"➖ **Deleted text ({len(differences['deleted'])} items):**")
                    for deleted in differences['deleted'][:5]:  # Show first 5
                        st.write(f"- {deleted}")
                
                if differences.get('modified'):
                    st.warning(f"🔄 **Modified text ({len(differences['modified'])} items):**")
                    for modified in differences['modified'][:5]:  # Show first 5
                        st.write(f"Old: {modified.get('old', '')}")
                        st.write(f"New: {modified.get('new', '')}")
                        st.markdown("---")
                
                # Show HTML comparison if available
                html_comparison = page_comparison.get('html_comparison')
                if html_comparison:
                    st.subheader("🔍 Detailed Comparison")
                    
                    # Determine text direction
                    language = page_comparison.get('language', 'en')
                    is_rtl = is_rtl_language(language)
                    
                    if is_rtl:
                        st.markdown('<div class="rtl-text">', unsafe_allow_html=True)
                    
                    import streamlit.components.v1 as components
                    components.html(html_comparison, height=400, scrolling=True)
                    
                    if is_rtl:
                        st.markdown('</div>', unsafe_allow_html=True)
            
            else:
                st.success("✅ This page is identical in both documents")

def display_ai_analysis_section():
    """Display AI-powered analysis section."""
    if not st.session_state.comparison_results:
        return
    
    st.header("🤖 AI-Powered Analysis")
    
    if not openrouter_client.is_configured():
        st.warning("⚠️ Configure OpenRouter API key in the sidebar to enable AI analysis")
        return
    
    # Analysis type selection
    analysis_types = openrouter_client.get_analysis_types()
    analysis_options = [f"{atype['name']} - {atype['description']}" for atype in analysis_types]
    
    col1, col2 = st.columns(2)
    
    with col1:
        selected_analysis_display = st.selectbox(
            "Analysis Type",
            options=analysis_options,
            index=0
        )
        
        # Get the actual analysis type ID
        selected_analysis_idx = analysis_options.index(selected_analysis_display)
        analysis_type = analysis_types[selected_analysis_idx]['id']
    
    with col2:
        # Extract text from processed PDF results for AI analysis
        doc1_text = ""
        doc2_text = ""
        
        # Method 1: Use stored PDF results (most reliable)
        pdf1_results = st.session_state.get('pdf1_results', [])
        pdf2_results = st.session_state.get('pdf2_results', [])
        
        if pdf1_results:
            doc1_text = "\n\n".join([page.get('text', '') for page in pdf1_results[:10]])  # Limit to first 10 pages
        
        if pdf2_results:
            doc2_text = "\n\n".join([page.get('text', '') for page in pdf2_results[:10]])  # Limit to first 10 pages
        
        # Method 2: Fallback to direct PDF extraction if stored results not available
        if not doc1_text.strip() and st.session_state.pdf1_data:
            try:
                st.info("🔄 Extracting text from Document 1...")
                sample_pages = pdf_handler.extract_text_with_pdfplumber(st.session_state.pdf1_data['path'])
                if sample_pages:
                    doc1_text = "\n\n".join([page.get('text', '') for page in sample_pages[:10] if page.get('text', '').strip()])
                if not doc1_text.strip():
                    # Try OCR as last resort
                    st.info("📝 Attempting OCR extraction for Document 1...")
                    ocr_results = ocr_processor.extract_text_from_pdf(st.session_state.pdf1_data['path'], "en")
                    if ocr_results:
                        doc1_text = "\n\n".join([page.get('text', '') for page in ocr_results[:10] if page.get('text', '').strip()])
            except Exception as e:
                st.warning(f"Could not extract text from Document 1: {str(e)}")
                doc1_text = ""
                
        if not doc2_text.strip() and st.session_state.pdf2_data:
            try:
                st.info("🔄 Extracting text from Document 2...")
                sample_pages = pdf_handler.extract_text_with_pdfplumber(st.session_state.pdf2_data['path'])
                if sample_pages:
                    doc2_text = "\n\n".join([page.get('text', '') for page in sample_pages[:10] if page.get('text', '').strip()])
                if not doc2_text.strip():
                    # Try OCR as last resort
                    st.info("📝 Attempting OCR extraction for Document 2...")
                    ocr_results = ocr_processor.extract_text_from_pdf(st.session_state.pdf2_data['path'], "en")
                    if ocr_results:
                        doc2_text = "\n\n".join([page.get('text', '') for page in ocr_results[:10] if page.get('text', '').strip()])
            except Exception as e:
                st.warning(f"Could not extract text from Document 2: {str(e)}")
                doc2_text = ""
        
        total_text_length = len(doc1_text) + len(doc2_text)
        estimated_cost = openrouter_client.estimate_cost(total_text_length, st.session_state.get('selected_ai_model', 'openai/gpt-4o-mini'))
        
        st.metric("Estimated Cost", estimated_cost)
    
    # Analysis button
    if st.button("🚀 Start AI Analysis", type="primary"):
        if not doc1_text.strip() or not doc2_text.strip():
            st.error("❌ Could not extract text from documents for analysis")
            return
        
        with st.spinner("🤖 AI is analyzing the document differences..."):
            try:
                # Get detected languages for context
                languages = [lang for lang, conf in st.session_state.detected_languages] if st.session_state.detected_languages else None
                
                ai_results = openrouter_client.analyze_document_differences(
                    doc1_text=doc1_text,
                    doc2_text=doc2_text,
                    languages=languages,
                    model=st.session_state.get('selected_ai_model', 'openai/gpt-4o-mini'),
                    analysis_type=analysis_type
                )
                
                st.session_state.ai_analysis_results = ai_results
                
            except Exception as e:
                st.error(f"❌ AI analysis failed: {str(e)}")
                st.info("💡 Check your API key and try again")
    
    # Display results if available
    if st.session_state.ai_analysis_results:
        results = st.session_state.ai_analysis_results
        
        if results.get('success', False):
            st.success("✅ AI Analysis Complete!")
            
            # Analysis content
            st.subheader("📊 Analysis Results")
            st.markdown(results['analysis'])
            
            # Usage statistics
            with st.expander("📈 Usage Statistics"):
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Model Used", results.get('model_used', 'Unknown'))
                with col2:
                    st.metric("Total Tokens", results.get('tokens_used', 0))
                with col3:
                    st.metric("Cost", f"~{estimated_cost}")
            
            # Export analysis
            if st.button("💾 Export AI Analysis"):
                analysis_text = f"""
AI Document Analysis Report
===========================

Model: {results.get('model_used', 'Unknown')}
Analysis Type: {analysis_type.title()}
Languages Detected: {', '.join(languages) if languages else 'Auto-detected'}
Tokens Used: {results.get('tokens_used', 0)}

Analysis Results:
{results['analysis']}

Generated by Polyglot PDF Diff - AI Analysis
"""
                st.download_button(
                    label="📄 Download Analysis Report",
                    data=analysis_text,
                    file_name="ai_analysis_report.txt",
                    mime="text/plain"
                )
        else:
            st.error(f"❌ Analysis failed: {results.get('error', 'Unknown error')}")

def display_language_test_section():
    """Display language detection test section."""
    with st.expander("🧪 Test Language Detection", expanded=False):
        st.subheader("Language Detection Test")
        
        test_text = st.text_area(
            "Enter text to test language detection:",
            height=100,
            placeholder="Enter text in any supported language..."
        )
        
        if test_text:
            # Detect language
            detected_lang, confidence = language_detector.detect_language(test_text)
            
            # Get language name
            lang_info = LANGUAGE_PACKS.get(detected_lang, {})
            lang_name = lang_info.get('name', detected_lang)
            lang_flag = lang_info.get('flag', '🌐')
            
            # Display results
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Detected Language", f"{lang_flag} {lang_name}")
            
            with col2:
                st.metric("Confidence", f"{confidence:.2%}")
            
            with col3:
                st.metric("Text Direction", "RTL" if is_rtl_language(detected_lang) else "LTR")
            
            # Show text with appropriate styling
            if is_rtl_language(detected_lang):
                st.markdown(f'<div class="rtl-text">{test_text}</div>', unsafe_allow_html=True)
            else:
                st.write(test_text)

def main():
    """Main application function."""
    # Initialize session state
    initialize_session_state()
    
    # Create header
    create_header()
    
    # Create sidebar
    create_sidebar()
    
    # Handle file uploads
    pdf1_data, pdf2_data = handle_file_upload()
    
    # Show processing button and handle processing
    if pdf1_data and pdf2_data:
        st.markdown("---")
        
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col2:
            if st.button("🚀 Start Comparison", type="primary", use_container_width=True):
                # Reset processing state
                st.session_state.pdf1_processed = False
                st.session_state.pdf2_processed = False
                st.session_state.comparison_results = None
                
                # Process documents
                pdf1_results, pdf2_results = display_processing_progress(pdf1_data, pdf2_data)
                
                if pdf1_results and pdf2_results:
                    st.success("🎉 Comparison completed successfully!")
                    st.rerun()
    
    # Display results if available
    if st.session_state.comparison_results:
        st.markdown("---")
        display_comparison_results()
        
        # AI Analysis section
        if openrouter_client.is_configured():
            st.markdown("---")
            display_ai_analysis_section()
    
    # Language detection test section
    st.markdown("---")
    display_language_test_section()
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666;">
        <p>🌍 <strong>Polyglot PDF Diff</strong> - Multilingual PDF Comparison Tool</p>
        <p>Supports 50+ languages including Arabic, Hindi, Chinese, Japanese, Korean, and many more!</p>
        <p>Built with ❤️ using Streamlit, Tesseract OCR, and advanced language processing</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        st.error(f"❌ Application error: {str(e)}")
        st.info("Please refresh the page and try again. If the problem persists, check the server logs.")

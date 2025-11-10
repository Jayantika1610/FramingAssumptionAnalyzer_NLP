import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from collections import defaultdict
import re

st.set_page_config(
    page_title="Science News Framing Analyzer",
    layout="wide"
)

def detect_framing_type(text):
    text = str(text).lower()
    
    framing_patterns = {
        'progress_frame': {
            'indicators': ['breakthrough', 'advance', 'progress', 'innovation', 'discover', 
                          'revolutionize', 'transform', 'improve', 'develop', 'achieve'],
            'weight': 2.0
        },
        'risk_frame': {
            'indicators': ['risk', 'danger', 'concern', 'threat', 'warning', 'problem',
                          'could harm', 'may cause', 'potential danger', 'alarming'],
            'weight': 2.0
        },
        'conflict_frame': {
            'indicators': ['debate', 'controversial', 'dispute', 'disagree', 'critics say',
                          'opponents', 'battle', 'fight', 'versus', 'divided'],
            'weight': 1.5
        },
        'human_impact_frame': {
            'indicators': ['patients', 'people', 'lives', 'families', 'communities',
                          'health', 'wellbeing', 'quality of life', 'suffering'],
            'weight': 1.8
        },
        'economic_frame': {
            'indicators': ['cost', 'funding', 'investment', 'profit', 'market', 'economy',
                          'billion', 'million', 'expensive', 'affordable'],
            'weight': 1.5
        },
        'urgency_frame': {
            'indicators': ['urgent', 'immediate', 'now', 'must act', 'critical', 'emergency',
                          'running out', 'before it\'s too late', 'pressing'],
            'weight': 2.0
        }
    }
    
    frame_scores = {}
    
    for frame_type, data in framing_patterns.items():
        score = sum(data['weight'] for indicator in data['indicators'] if indicator in text)
        if score > 0:
            frame_scores[frame_type] = score
    
    if not frame_scores:
        return {'primary_frame': 'neutral', 'frame_intensity': 0, 'all_frames': {}}
    
    sorted_frames = sorted(frame_scores.items(), key=lambda x: x[1], reverse=True)
    
    return {
        'primary_frame': sorted_frames[0][0],
        'frame_intensity': sorted_frames[0][1],
        'all_frames': frame_scores
    }

def extract_assumptions(text):
    text = str(text).lower()
    
    assumption_categories = {
        'techno_optimism': {
            'patterns': ['technology will', 'ai can solve', 'future of', 'cutting-edge', 
                        'digital transformation', 'innovation solves'],
            'assumption': 'Technology inherently improves human life'
        },
        'nature_vs_synthetic': {
            'patterns': ['natural remedy', 'organic', 'chemical-free', 'all-natural'],
            'assumption': 'Natural substances are safer than synthetic ones'
        },
        'growth_imperative': {
            'patterns': ['economic growth', 'scale up', 'expand', 'maximize', 'accelerate'],
            'assumption': 'Growth and expansion are always positive'
        },
        'scientific_objectivity': {
            'patterns': ['studies show', 'research proves', 'scientists confirm', 
                        'evidence suggests', 'science says'],
            'assumption': 'Science provides purely objective truth'
        }
    }
    
    detected = []
    for assumption_type, data in assumption_categories.items():
        matches = [p for p in data['patterns'] if p in text]
        if matches:
            detected.append({
                'type': assumption_type.replace('_', ' ').title(),
                'assumption': data['assumption'],
                'evidence': matches
            })
    
    return detected

def analyze_sentiment(text):
    text = str(text).lower()
    
    positive = ['breakthrough', 'success', 'effective', 'promising', 'innovative', 
               'excellent', 'remarkable', 'beneficial']
    negative = ['risk', 'danger', 'problem', 'failed', 'crisis', 'concerning', 'harmful']
    
    pos_count = sum(1 for word in positive if word in text)
    neg_count = sum(1 for word in negative if word in text)
    
    total = pos_count + neg_count
    if total == 0:
        return 'Neutral', 0.5
    
    sentiment_score = pos_count / total
    
    if sentiment_score > 0.6:
        return 'Positive', sentiment_score
    elif sentiment_score < 0.4:
        return 'Negative', 1 - sentiment_score
    else:
        return 'Neutral', 0.5

st.title("Science News Framing Analyzer")
st.markdown("### Exposing How Journalism Shapes Public Opinion")

tab1, tab2, tab3 = st.tabs(["Analyze Article", "Dataset Statistics", "About"])

with tab1:
    st.header("Analyze a News Article")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        input_method = st.radio("Choose input method:", ["Paste Text", "Load Example"])
        
        if input_method == "Load Example":
            example = st.selectbox("Select example:", [
                "AI Breakthrough",
                "Climate Crisis",
                "Medical Discovery"
            ])
            
            examples = {
                "AI Breakthrough": "Revolutionary AI breakthrough promises to transform healthcare. Scientists develop cutting-edge machine learning algorithm that can detect cancer with 95% accuracy. This innovative technology will help millions of patients worldwide, marking a major advancement in medical diagnosis.",
                "Climate Crisis": "Alarming new study reveals devastating climate risks. Scientists warn that rising temperatures pose immediate threat to coastal communities. The research highlights urgent need for action before it's too late, as extreme weather events become more frequent and dangerous.",
                "Medical Discovery": "Researchers discover natural remedy shows promising results in clinical trials. The organic compound, derived from plants, demonstrates effective treatment potential. Studies show the chemical-free alternative could benefit patients seeking holistic healthcare options."
            }
            
            article_text = st.text_area("Article Text:", examples[example], height=200)
        else:
            article_text = st.text_area("Paste article text here:", height=200, 
                                       placeholder="Enter the title and content of a science news article...")
    
    with col2:
        st.markdown("### Quick Guide")
        st.info("""
        **Framing Types:**
        - Progress: Innovation focus
        - Risk: Danger emphasis  
        - Human Impact: People focus
        - Economic: Financial angle
        - Urgency: Time pressure
        - Conflict: Debate focus
        """)
    
    if st.button("Analyze Framing", type="primary", use_container_width=True):
        if article_text:
            with st.spinner("Analyzing article..."):
                framing = detect_framing_type(article_text)
                assumptions = extract_assumptions(article_text)
                sentiment, sentiment_score = analyze_sentiment(article_text)
                
                st.success("Analysis Complete!")
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Primary Frame", 
                             framing['primary_frame'].replace('_frame', '').replace('_', ' ').title(),
                             delta=f"Intensity: {framing['frame_intensity']:.1f}")
                
                with col2:
                    st.metric("Sentiment", sentiment, 
                             delta=f"Score: {sentiment_score:.2f}")
                
                with col3:
                    st.metric("Assumptions Detected", len(assumptions))
                
                if framing['all_frames']:
                    st.subheader("Frame Breakdown")
                    
                    frame_df = pd.DataFrame([
                        {'Frame': k.replace('_frame', '').replace('_', ' ').title(), 
                         'Score': v}
                        for k, v in framing['all_frames'].items()
                    ]).sort_values('Score', ascending=True)
                    
                    fig = px.bar(frame_df, x='Score', y='Frame', orientation='h',
                                color='Score', color_continuous_scale='Viridis',
                                title="Framing Intensity by Type")
                    fig.update_layout(showlegend=False, height=300)
                    st.plotly_chart(fig, use_container_width=True)
                
                if assumptions:
                    st.subheader("Hidden Assumptions Detected")
                    for assumption in assumptions:
                        with st.expander(f"🔸 {assumption['type']}"):
                            st.write(f"**Assumption:** {assumption['assumption']}")
                            st.write(f"**Evidence:** {', '.join(assumption['evidence'][:3])}")
                else:
                    st.info("No strong ideological assumptions detected in this article.")
                
                st.subheader("Inference")
                
                frame_name = framing['primary_frame'].replace('_frame', '').replace('_', ' ').title()
                
                interpretations = {
                    'Progress': "This article emphasizes innovation and advancement. Readers may form overly optimistic views about the technology/discovery.",
                    'Risk': "This article emphasizes potential dangers. Readers may become fearful or resistant to the development.",
                    'Human Impact': "This article focuses on real people affected. Creates emotional connection and empathy.",
                    'Economic': "This article frames the topic through financial lens. May prioritize profit over other considerations.",
                    'Urgency': "This article creates time pressure. May lead to hasty decisions or anxiety.",
                    'Conflict': "This article presents the topic as contested. Shows lack of consensus.",
                    'Neutral': "This article presents information factually with minimal framing."
                }
                
                st.info(interpretations.get(frame_name, "Analysis complete."))
                
        else:
            st.warning("Please enter some text to analyze!")

with tab2:
    st.header("Dataset Statistics")
    
    try:
        df = pd.read_csv('analyzed_results.csv')
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Articles", len(df))
        with col2:
            st.metric("Sources", df['source'].nunique())
        with col3:
            st.metric("Topics", df['main_topic'].nunique())
        with col4:
            avg_intensity = df['frame_intensity'].mean()
            st.metric("Avg Intensity", f"{avg_intensity:.2f}")
        
        st.subheader("Framing Distribution Across Dataset")
        
        frame_counts = df['primary_frame'].value_counts()
        frame_df = pd.DataFrame({
            'Frame': frame_counts.index,
            'Count': frame_counts.values
        })
        frame_df['Frame'] = frame_df['Frame'].str.replace('_frame', '').str.replace('_', ' ').str.title()
        
        fig = px.pie(frame_df, values='Count', names='Frame', 
                    title='Distribution of Framing Types',
                    color_discrete_sequence=px.colors.qualitative.Set3)
        st.plotly_chart(fig, use_container_width=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Top Sources by Articles")
            source_counts = df['source'].value_counts().head(10)
            fig = px.bar(x=source_counts.values, y=source_counts.index, orientation='h',
                        labels={'x': 'Articles', 'y': 'Source'},
                        color=source_counts.values, color_continuous_scale='Blues')
            fig.update_layout(showlegend=False, height=400)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("Framing by Topic")
            topic_frame = df.groupby('main_topic')['primary_frame'].agg(lambda x: x.mode()[0] if len(x) > 0 else 'neutral')
            topic_df = pd.DataFrame({
                'Topic': topic_frame.index,
                'Dominant Frame': topic_frame.values
            })
            topic_df['Topic'] = topic_df['Topic'].str.replace('_', ' ').str.title()
            topic_df['Dominant Frame'] = topic_df['Dominant Frame'].str.replace('_frame', '').str.replace('_', ' ').str.title()
            
            st.dataframe(topic_df, use_container_width=True, hide_index=True)
        
        st.subheader("Source Bias Heatmap")
        source_frame_pivot = pd.crosstab(df['source'], df['primary_frame'])
        source_frame_pivot.columns = [col.replace('_frame', '').replace('_', ' ').title() 
                                      for col in source_frame_pivot.columns]
        
        fig = px.imshow(source_frame_pivot, 
                       labels=dict(x="Frame Type", y="Source", color="Count"),
                       aspect="auto", color_continuous_scale='RdYlBu_r')
        fig.update_layout(height=600)
        st.plotly_chart(fig, use_container_width=True)
        
    except FileNotFoundError:
        st.error("analyzed_results.csv not found. Please run the analysis first!")
        st.info("Run `python clean_analysis.py` to generate the dataset.")

with tab3:
    st.header("About This Project")
    
    st.markdown("""
    ### Framing and Assumption Mapping in Science News
    
    **What is Framing?**
    
    Framing is how journalists choose to present information. The same scientific discovery can be told as:
    - A breakthrough (progress frame)
    - A potential risk (risk frame)
    - An economic opportunity (economic frame)
    
    **How It Works:**
    
    1. **Frame Detection** - Identifies 6 types of frames using linguistic patterns
    2. **Assumption Mapping** - Extracts ideological worldviews from text
    3. **Sentiment Analysis** - Measures emotional tone
    4. **Comparative Analysis** - Shows how sources differ
    
    **Technical Approach:**
    
    - Lexicon-based NLP with weighted scoring
    - Pattern matching for discourse markers
    - Frame theory from communications research
    - Comparative corpus analysis
    
    """)
    
    st.info("This tool promotes media literacy by making invisible framing visible.")

st.sidebar.title("Settings")
st.sidebar.markdown("---")
st.sidebar.markdown("### About")
st.sidebar.info("This dashboard analyzes framing in science journalism to promote transparency and critical thinking.")
st.sidebar.markdown("### Quick Stats")

try:
    df = pd.read_csv('analyzed_results.csv')
    st.sidebar.metric("Articles Analyzed", len(df))
    st.sidebar.metric("Most Common Frame", 
                     df['primary_frame'].mode()[0].replace('_frame', '').replace('_', ' ').title())
except:
    st.sidebar.warning("No dataset loaded")
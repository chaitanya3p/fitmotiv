import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np
from datetime import datetime, timedelta
import time

# Config - No API keys needed!
st.set_page_config(page_title="FitMotivAI v2", layout="wide", initial_sidebar_state="expanded")
st.markdown("""
    <style>
    .metric-container {background: linear-gradient(45deg, #10b981, #059669); color: white; padding: 1rem; border-radius: 10px;}
    </style>
""", unsafe_allow_html=True)

# Session state for persistence
if 'logs' not in st.session_state: st.session_state.logs = []
if 'streak' not in st.session_state: st.session_state.streak = 0
if 'timer' not in st.session_state: st.session_state.timer = 0
if 'motivations' not in st.session_state: 
    st.session_state.motivations = [
        "You're stronger than your excuses! 💪",
        "One more rep = one more reason to be proud! 🔥",
        "Consistency beats perfection every time! ✅"
    ]

def generate_motivation(mood, steps, goal):
    """Rule-based motivation (no API needed)"""
    progress = steps / goal * 100
    if mood >= 8 and progress > 90:
        return "You're on FIRE! 🔥 Keep crushing those goals!"
    elif mood >= 6:
        return f"Great work! You're {progress:.0f}% to your goal. Just 3 more exercises! 💥"
    elif steps > goal * 0.5:
        return "Halfway there! Push through - you've got this! 🏃‍♂️"
    else:
        return "Every step counts! Start small, dream big! 🌟"

def log_workout(steps, mood, duration):
    log = {
        'date': datetime.now().strftime('%Y-%m-%d %H:%M'),
        'steps': steps,
        'mood': mood,
        'duration': duration,
        'streak': st.session_state.streak
    }
    st.session_state.logs.append(log)
    st.session_state.streak += 1
    return log

# Header
st.title("🚀 FitMotivAI v2 - Daily Fitness Coach")
st.markdown("---")

# Sidebar - Daily inputs
with st.sidebar:
    st.header("📱 Quick Log")
    steps = st.number_input("👟 Steps", 0, 20000, 7500, 100)
    mood = st.slider("😊 Mood", 1, 10, 7)
    duration = st.number_input("⏱️ Workout (mins)", 0, 120, 30, 5)
    
    if st.button("💾 Save Workout", use_container_width=True, type="primary"):
        log = log_workout(steps, mood, duration)
        st.session_state.last_log = log
        st.success("Workout logged! 🎉")
        st.balloons()
        st.rerun()

# Main content - 3 responsive columns
col1, col2, col3 = st.columns([1, 1, 1])

with col1:
    st.markdown('<div class="metric-container">', unsafe_allow_html=True)
    progress_pct = (steps / 10000) * 100 if steps else 0
    st.metric("Daily Progress", f"{steps:,}", f"{progress_pct:.0f}%")
    st.markdown('</div>', unsafe_allow_html=True)
    
    if st.button("✨ Get Motivation", use_container_width=True):
        motivation = generate_motivation(mood, steps, 10000)
        st.session_state.current_motivation = motivation
        st.success(motivation)

with col2:
    minutes, seconds = divmod(st.session_state.timer, 60)
    st.metric("🔥 Live Timer", f"{minutes}:{seconds:02d}", f"{st.session_state.streak} day streak")
    
    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("▶️ Start", use_container_width=True):
            st.session_state.timer_running = True
    with col_b:
        if st.button("⏹️ Stop", use_container_width=True):
            st.session_state.timer_running = False

with col3:
    st.metric("📈 This Week", f"{len(st.session_state.logs)}", "workouts")
    st.info(f"**Next Goal**: {10000 - steps:,} more steps!")

# Auto-timer
if st.session_state.get('timer_running', False):
    st.session_state.timer += 1
    time.sleep(1)
    st.rerun()

# Charts section
st.markdown("---")
if st.session_state.logs:
    df = pd.DataFrame(st.session_state.logs[-7:])  # Last 7 days
    
    col1, col2 = st.columns(2)
    with col1:
        fig_steps = px.bar(df, x='date', y='steps', title="Daily Steps", color='steps')
        st.plotly_chart(fig_steps, use_container_width=True)
    
    with col2:
        fig_mood = px.line(df, x='date', y='mood', title="Mood Trend", markers=True)
        st.plotly_chart(fig_mood, use_container_width=True)

# CSV Export
st.markdown("---")
if st.button("📥 Download Logs"):
    df = pd.DataFrame(st.session_state.logs)
    csv = df.to_csv(index=False).encode('utf-8')
    st.download_button("Download CSV", csv, "fitmotivai_logs.csv", "text/csv")

st.caption("⭐ No API keys needed! Fully local + real-time.")

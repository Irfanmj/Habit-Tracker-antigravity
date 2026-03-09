document.addEventListener('DOMContentLoaded', () => {
    // API URL Prefix
    const API_URL = '/api/v1/habits';

    const greetingText = document.getElementById('greeting-text');
    const currentDateEl = document.getElementById('current-date');
    
    // Stats elements
    const statsTotalCompleted = document.getElementById('stats-total-completed');
    const statsBestStreak = document.getElementById('stats-best-streak');

    // Lists
    const todayHabitsList = document.getElementById('habits-list');
    const allHabitsList = document.getElementById('all-habits-list');
    const emptyState = document.getElementById('empty-state');

    // Modal elements
    const addHabitBtn = document.getElementById('add-habit-btn');
    const addHabitModal = document.getElementById('add-habit-modal');
    const closeModalBtn = document.getElementById('close-modal-btn');
    const addHabitForm = document.getElementById('add-habit-form');

    // Toast
    const toast = document.getElementById('toast');

    // Formatting date
    const today = new Date();
    const options = { weekday: 'short', month: 'short', day: 'numeric' };
    currentDateEl.innerText = today.toLocaleDateString('en-US', options);

    // Set Greeting based on time
    const hour = today.getHours();
    if (hour < 12) greetingText.innerText = "Good morning,";
    else if (hour < 18) greetingText.innerText = "Good afternoon,";
    else greetingText.innerText = "Good evening,";

    // Show Custom Toast Method
    function showToast(message) {
        toast.innerText = message;
        toast.classList.add('show');
        setTimeout(() => {
            toast.classList.remove('show');
        }, 3000);
    }

    // Modal Logic
    addHabitBtn.addEventListener('click', () => {
        addHabitModal.classList.add('active');
    });

    closeModalBtn.addEventListener('click', () => {
        addHabitModal.classList.remove('active');
        addHabitForm.reset();
    });

    // Close on backdrop click
    addHabitModal.addEventListener('click', (e) => {
        if (e.target === addHabitModal) {
            addHabitModal.classList.remove('active');
        }
    });

    // Fetch Data
    async function fetchHabits() {
        try {
            const res = await fetch(API_URL + '/');
            if (res.ok) {
                const habits = await res.json();
                renderHabits(habits);
            } else {
                showToast("Failed to fetch habits.");
            }
        } catch (error) {
            showToast("Error connecting to server.");
        }
    }

    async function fetchTodayHabits() {
        try {
            const res = await fetch(API_URL + '/today');
            if (res.ok) {
                const habits = await res.json();
                renderTodayHabits(habits);
            }
        } catch (error) {
            console.error("Error fetching today habits", error);
        }
    }

    // Is habit completed today? (helper function leveraging streak logic)
    // Unfortunately, the API currently only tells us streak, but we can infer if completed today:
    // Actually, we don't return "is_completed_today" in HabitResponse. Let's do a simple workaround:
    // If current_streak > 0 AND NOT is_broken, it might be completed. 
    // Wait, the backend logic sets current_streak = 0 if broken. So we need completion history to be perfectly sure.
    // For now, let's just allow the user to click it. If they complete it, we style it completely.
    // We will track local state for completed things.
    let localCompletedHabitIds = new Set(); 

    function renderHabitCard(habit, isGrid = false) {
        const isCompletedLocally = localCompletedHabitIds.has(habit.id);
        const cardClass = isCompletedLocally ? 'habit-card completed' : 'habit-card';
        
        let streakHtml = '';
        if (habit.current_streak > 0) {
            streakHtml = `
                <div class="streak-badge">
                    <ion-icon name="flame"></ion-icon>
                    ${habit.current_streak}
                </div>
            `;
        } else if (habit.is_broken && habit.longest_streak > 0) {
            streakHtml = `
                <div class="streak-badge broken" title="Streak broken">
                    <ion-icon name="snow-outline"></ion-icon>
                    Broken
                </div>
            `;
        }

        return `
            <div class="${cardClass}" id="habit-card-${habit.id}" data-id="${habit.id}">
                ${!isGrid ? `<span class="frequency-badge">${habit.frequency}</span>` : ''}
                <div class="habit-card-header">
                    <div>
                        <h3 class="habit-title">${habit.name}</h3>
                        ${habit.description ? `<p class="habit-desc">${habit.description}</p>` : ''}
                    </div>
                    <button class="done-btn" onclick="completeHabit(${habit.id})" aria-label="Mark done">
                        <ion-icon name="${isCompletedLocally ? 'checkmark' : 'ellipse-outline'}"></ion-icon>
                    </button>
                </div>
                <div class="habit-meta">
                    ${streakHtml}
                    ${isGrid && habit.longest_streak > 0 ? `<span style="font-size: 12px; color: var(--text-secondary);">Best: ${habit.longest_streak}</span>` : ''}
                </div>
            </div>
        `;
    }

    function renderTodayHabits(habits) {
        todayHabitsList.innerHTML = '';
        
        if (habits.length === 0) {
            emptyState.style.display = 'flex';
        } else {
            emptyState.style.display = 'none';
            habits.forEach(habit => {
                todayHabitsList.innerHTML += renderHabitCard(habit, false);
            });
        }
    }

    function renderHabits(habits) {
        allHabitsList.innerHTML = '';
        let totalCompletions = 0;
        let bestStreakOverall = 0;

        habits.forEach(habit => {
            // Stats calculation
            bestStreakOverall = Math.max(bestStreakOverall, habit.longest_streak);
            // We don't have total completions in the schema yet, but let's mock it using longest streak
            
            allHabitsList.innerHTML += renderHabitCard(habit, true);
        });

        // Try to fetch actual completions for stats if needed, but for now we'll just show Best Streak
        statsBestStreak.innerText = bestStreakOverall;
    }

    // Expose completeHabit to window so the inline onclick can use it
    window.completeHabit = async function(id) {
        if (localCompletedHabitIds.has(id)) {
            showToast("Already marked as completed!");
            return;
        }

        try {
            const res = await fetch(`${API_URL}/${id}/complete`, {
                method: 'POST'
            });

            if (res.ok) {
                localCompletedHabitIds.add(id);
                // Update UI immediately for responsiveness
                const cards = document.querySelectorAll(`#habit-card-${id}`);
                cards.forEach(card => {
                    card.classList.add('completed');
                    const icon = card.querySelector('.done-btn ion-icon');
                    if (icon) icon.setAttribute('name', 'checkmark');
                });
                
                showToast("Habit marked as completed!");
                
                // Refresh data to update streaks
                setTimeout(() => {
                    loadData();
                }, 1000);
            } else {
                showToast("Failed to complete habit.");
            }
        } catch (error) {
            showToast("Error completing habit.");
        }
    }

    // Add New Habit
    addHabitForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const name = document.getElementById('habit-name').value;
        const description = document.getElementById('habit-desc').value;
        const frequency = document.querySelector('input[name="frequency"]:checked').value;

        try {
            const res = await fetch(API_URL + '/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ name, description, frequency })
            });

            if (res.ok) {
                addHabitModal.classList.remove('active');
                addHabitForm.reset();
                showToast("Habit created successfully!");
                loadData();
            } else {
                const data = await res.json();
                showToast(data.detail || "Failed to create habit.");
            }
        } catch (error) {
            showToast("Error creating habit.");
        }
    });

    // Helper to get total completions across all habits
    async function loadStats() {
        try {
            // Quick hack to get total completions: loop through all habits and fetch completions length
            const res = await fetch(API_URL + '/');
            if (res.ok) {
                const habits = await res.json();
                
                let total = 0;
                // Wait for all fetch calls to finish
                const promises = habits.map(h => fetch(`${API_URL}/${h.id}/completions`).then(r => r.json()));
                const allCompletions = await Promise.all(promises);
                
                allCompletions.forEach(comps => {
                    if (Array.isArray(comps)) {
                        total += comps.length;
                    }
                });
                
                statsTotalCompleted.innerText = total;
            }
        } catch (e) {
            console.error(e);
        }
    }

    function loadData() {
        fetchHabits();
        fetchTodayHabits();
        loadStats();
    }

    // Initialization
    loadData();
});

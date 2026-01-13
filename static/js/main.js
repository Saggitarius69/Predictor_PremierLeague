/**
 * Premier League Match Predictor - Main JavaScript
 * Interactive functionality for prediction forms and UI
 */

// Global state
let currentModel = 'Random Forest';
let predictionHistory = [];
let availableModels = [];

// Preset match scenarios
const presets = {
    homeWin: {
        name: 'Home Win Scenario',
        description: 'Strong home team performance',
        data: {
            Team1: 'Arsenal', Team2: 'Brighton', Round: 20,
            FTHG: 3, FTAG: 1, 
            Home_Shots: 18, Away_Shots: 8, 
            Home_Shots_On_Target: 8, Away_Shots_On_Target: 3, 
            Home_Possession: 65, Away_Possession: 35,
            Home_Fouls: 8, Away_Fouls: 12,
            Home_Corners: 8, Away_Corners: 3,
            Home_Yellow_Cards: 1, Away_Yellow_Cards: 3,
            Home_Red_Cards: 0, Away_Red_Cards: 0
        }
    },
    balanced: {
        name: 'Balanced Match',
        description: 'Even match between teams',
        data: {
            Team1: 'Liverpool', Team2: 'Man City', Round: 20,
            FTHG: 1, FTAG: 1, 
            Home_Shots: 12, Away_Shots: 12, 
            Home_Shots_On_Target: 5, Away_Shots_On_Target: 5, 
            Home_Possession: 50, Away_Possession: 50,
            Home_Fouls: 10, Away_Fouls: 10,
            Home_Corners: 5, Away_Corners: 5,
            Home_Yellow_Cards: 2, Away_Yellow_Cards: 2,
            Home_Red_Cards: 0, Away_Red_Cards: 0
        }
    },
    awayWin: {
        name: 'Away Win Scenario',
        description: 'Strong away team performance',
        data: {
            Team1: 'Burnley', Team2: 'Man City', Round: 20,
            FTHG: 0, FTAG: 2, 
            Home_Shots: 10, Away_Shots: 15, 
            Home_Shots_On_Target: 3, Away_Shots_On_Target: 7, 
            Home_Possession: 35, Away_Possession: 65,
            Home_Fouls: 15, Away_Fouls: 8,
            Home_Corners: 4, Away_Corners: 7,
            Home_Yellow_Cards: 3, Away_Yellow_Cards: 1,
            Home_Red_Cards: 0, Away_Red_Cards: 0
        }
    },
    highScoring: {
        name: 'High Scoring Match',
        description: 'Lots of goals and action',
        data: {
            Team1: 'Liverpool', Team2: 'Arsenal', Round: 20,
            FTHG: 4, FTAG: 3, 
            Home_Shots: 20, Away_Shots: 18, 
            Home_Shots_On_Target: 12, Away_Shots_On_Target: 10, 
            Home_Possession: 55, Away_Possession: 45,
            Home_Fouls: 12, Away_Fouls: 14,
            Home_Corners: 10, Away_Corners: 8,
            Home_Yellow_Cards: 2, Away_Yellow_Cards: 3,
            Home_Red_Cards: 0, Away_Red_Cards: 1
        }
    },
    defensive: {
        name: 'Defensive Battle',
        description: 'Low scoring, defensive match',
        data: {
            Team1: 'Burnley', Team2: 'Sheffield Utd', Round: 20,
            FTHG: 0, FTAG: 0, 
            Home_Shots: 6, Away_Shots: 4, 
            Home_Shots_On_Target: 2, Away_Shots_On_Target: 1, 
            Home_Possession: 45, Away_Possession: 55,
            Home_Fouls: 18, Away_Fouls: 16,
            Home_Corners: 3, Away_Corners: 2,
            Home_Yellow_Cards: 4, Away_Yellow_Cards: 3,
            Home_Red_Cards: 0, Away_Red_Cards: 0
        }
    }
};

// Initialize application
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
    setupEventListeners();
    loadAvailableModels();
});

/**
 * Initialize the application
 */
function initializeApp() {
    console.log('🚀 Premier League Predictor initialized');
    
    // Set up mobile navigation
    setupMobileNavigation();
    
    // Initialize prediction form if present
    if (document.getElementById('predictionForm')) {
        initializePredictionForm();
    }
    
    // Initialize model comparison if present
    if (document.querySelector('.model-selector')) {
        initializeModelComparison();
    }
    
    // Add smooth scrolling
    document.documentElement.style.scrollBehavior = 'smooth';
}

/**
 * Setup event listeners
 */
function setupEventListeners() {
    // Prediction form submission
    const predictionForm = document.getElementById('predictionForm');
    if (predictionForm) {
        predictionForm.addEventListener('submit', handlePredictionSubmit);
    }
    
    // Model selection
    const modelSelect = document.getElementById('model');
    if (modelSelect) {
        modelSelect.addEventListener('change', handleModelChange);
    }
    
    // Preset buttons
    document.querySelectorAll('.preset-btn').forEach(btn => {
        btn.addEventListener('click', handlePresetClick);
    });
    
    // Model comparison buttons
    document.querySelectorAll('.model-option').forEach(option => {
        option.addEventListener('click', handleModelOptionClick);
    });
    
    // Form validation
    document.querySelectorAll('input[type="number"]').forEach(input => {
        input.addEventListener('input', validateInput);
        input.addEventListener('blur', validateInput);
    });
    
    // Keyboard shortcuts
    document.addEventListener('keydown', handleKeyboardShortcuts);
}

/**
 * Setup mobile navigation
 */
function setupMobileNavigation() {
    const mobileToggle = document.querySelector('.mobile-menu-toggle');
    const navLinks = document.querySelector('.nav-links');
    
    if (mobileToggle && navLinks) {
        mobileToggle.addEventListener('click', () => {
            navLinks.classList.toggle('mobile-open');
        });
        
        // Close mobile menu when clicking outside
        document.addEventListener('click', (e) => {
            if (!mobileToggle.contains(e.target) && !navLinks.contains(e.target)) {
                navLinks.classList.remove('mobile-open');
            }
        });
    }
}

/**
 * Initialize prediction form
 */
function initializePredictionForm() {
    // Add input validation
    const inputs = document.querySelectorAll('#predictionForm input[type="number"]');
    inputs.forEach(input => {
        // Add real-time validation
        input.addEventListener('input', function() {
            validateFormInput(this);
        });
        
        // Add visual feedback
        input.addEventListener('focus', function() {
            this.parentElement.classList.add('focused');
        });
        
        input.addEventListener('blur', function() {
            this.parentElement.classList.remove('focused');
        });
    });
    
    // Initialize with default values if empty
    setDefaultValues();
}

/**
 * Initialize model comparison
 */
function initializeModelComparison() {
    const modelOptions = document.querySelectorAll('.model-option');
    
    modelOptions.forEach(option => {
        option.addEventListener('click', function() {
            // Remove active class from all options
            modelOptions.forEach(opt => opt.classList.remove('active'));
            
            // Add active class to clicked option
            this.classList.add('active');
            
            // Update current model
            currentModel = this.dataset.model;
            
            // Update hidden input field
            const selectedModelInput = document.getElementById('selectedModel');
            if (selectedModelInput) {
                selectedModelInput.value = currentModel;
            }
            
            // Show model info
            showModelInfo(currentModel);
        });
    });
}

/**
 * Load available models from API
 */
async function loadAvailableModels() {
    try {
        const response = await fetch('/api/models');
        const data = await response.json();
        
        if (data.available_models) {
            availableModels = data.available_models;
            updateModelSelector(availableModels);
        }
    } catch (error) {
        console.error('Error loading models:', error);
        showAlert('Warning: Could not load model information', 'warning');
    }
}

/**
 * Update model selector with available models
 */
function updateModelSelector(models) {
    const modelSelect = document.getElementById('model');
    if (modelSelect) {
        modelSelect.innerHTML = '';
        models.forEach(model => {
            const option = document.createElement('option');
            option.value = model;
            option.textContent = model;
            modelSelect.appendChild(option);
        });
    }
    
    // Update model comparison section
    const modelSelector = document.querySelector('.model-selector');
    if (modelSelector && models.length > 0) {
        modelSelector.innerHTML = '';
        models.forEach((model, index) => {
            const option = document.createElement('div');
            option.className = `model-option ${index === 0 ? 'active' : ''}`;
            option.dataset.model = model;
            option.innerHTML = `
                <div class="model-name">${model}</div>
                <div class="model-description">${getModelDescription(model)}</div>
            `;
            modelSelector.appendChild(option);
        });
        
        // Re-initialize event listeners
        initializeModelComparison();
    }
}

/**
 * Get model description
 */
function getModelDescription(model) {
    const descriptions = {
        'Random Forest': 'Ensemble method with high accuracy',
        'Logistic Regression': 'Linear model with interpretable results',
        'SVM': 'Support Vector Machine with RBF kernel'
    };
    return descriptions[model] || 'Machine learning model';
}

/**
 * Handle prediction form submission
 */
async function handlePredictionSubmit(e) {
    e.preventDefault();
    
    // Show loading state
    showLoading(true);
    hideResults();
    
    // Get form data
    const formData = new FormData(e.target);
    const data = Object.fromEntries(formData.entries());
    
    // Validate data
    if (!validateFormData(data)) {
        showLoading(false);
        return;
    }
    
    // Transform form data to match API expectations
    const apiData = transformFormDataForAPI(data);
    
    try {
        // Make prediction request
        const response = await fetch('/api/predict', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(apiData)
        });
        
        const result = await response.json();
        
        if (result.success) {
            displayPredictionResult(result);
            addToPredictionHistory(result, data);
        } else {
            showAlert(`Error: ${result.error}`, 'error');
            if (result.details) {
                console.error('Prediction error details:', result.details);
            }
        }
    } catch (error) {
        console.error('Prediction request failed:', error);
        showAlert('Error: Could not connect to prediction service', 'error');
    } finally {
        showLoading(false);
    }
}

/**
 * Transform form data to match API expectations
 */
function transformFormDataForAPI(formData) {
    // Create a simplified mapping for team encoding
    const teamMapping = {
        'Arsenal': 0, 'Aston Villa': 1, 'Bournemouth': 2, 'Brentford': 3, 'Brighton': 4,
        'Burnley': 5, 'Chelsea': 6, 'Crystal Palace': 7, 'Everton': 8, 'Fulham': 9,
        'Liverpool': 10, 'Luton': 11, 'Man City': 12, 'Man United': 13, 'Newcastle': 14,
        'Nottm Forest': 15, 'Sheffield Utd': 16, 'Tottenham': 17, 'West Ham': 18, 'Wolves': 19
    };
    
    // Calculate derived features
    const homeGoals = parseInt(formData.FTHG) || 0;
    const awayGoals = parseInt(formData.FTAG) || 0;
    const totalGoals = homeGoals + awayGoals;
    
    return {
        model: formData.model || 'Random Forest',
        'Team 1_encoded': teamMapping[formData.Team1] || 0,
        'Team 2_encoded': teamMapping[formData.Team2] || 1,
        'goal_difference': homeGoals - awayGoals,
        'total_goals': totalGoals,
        'home_goals_ratio': totalGoals > 0 ? homeGoals / totalGoals : 0.5,
        'Round': parseInt(formData.Round) || 20,
        'Home_Shots': parseInt(formData.Home_Shots) || 0,
        'Away_Shots': parseInt(formData.Away_Shots) || 0,
        'Home_Shots_On_Target': parseInt(formData.Home_Shots_On_Target) || 0,
        'Away_Shots_On_Target': parseInt(formData.Away_Shots_On_Target) || 0,
        'Home_Possession': parseInt(formData.Home_Possession) || 50,
        'Away_Possession': parseInt(formData.Away_Possession) || 50,
        'Home_Fouls': parseInt(formData.Home_Fouls) || 0,
        'Away_Fouls': parseInt(formData.Away_Fouls) || 0,
        'Home_Corners': parseInt(formData.Home_Corners) || 0,
        'Away_Corners': parseInt(formData.Away_Corners) || 0,
        'Home_Yellow_Cards': parseInt(formData.Home_Yellow_Cards) || 0,
        'Away_Yellow_Cards': parseInt(formData.Away_Yellow_Cards) || 0,
        'Home_Red_Cards': parseInt(formData.Home_Red_Cards) || 0,
        'Away_Red_Cards': parseInt(formData.Away_Red_Cards) || 0
    };
}

/**
 * Display prediction result
 */
function displayPredictionResult(result) {
    const resultCard = document.getElementById('resultCard');
    if (!resultCard) return;
    
    // Update result content
    const predictionResult = document.getElementById('predictionResult');
    const usedModel = document.getElementById('usedModel');
    const confidence = document.getElementById('confidence');
    const homeWinProb = document.getElementById('homeWinProb');
    const drawProb = document.getElementById('drawProb');
    const awayWinProb = document.getElementById('awayWinProb');
    
    if (predictionResult) {
        predictionResult.textContent = `🎯 ${result.prediction}`;
        predictionResult.className = `prediction-result ${result.prediction.toLowerCase().replace(' ', '-')}`;
    }
    
    if (usedModel) usedModel.textContent = result.model;
    if (confidence) confidence.textContent = `${result.confidence.toFixed(1)}%`;
    
    // Update probabilities with animations
    if (homeWinProb) {
        const homePercent = (result.probabilities.home_win * 100).toFixed(1);
        animateValue(homeWinProb, 0, homePercent, 800);
        updateProgressBar('home-progress', result.probabilities.home_win);
    }
    
    if (drawProb) {
        const drawPercent = (result.probabilities.draw * 100).toFixed(1);
        animateValue(drawProb, 0, drawPercent, 800);
        updateProgressBar('draw-progress', result.probabilities.draw);
    }
    
    if (awayWinProb) {
        const awayPercent = (result.probabilities.away_win * 100).toFixed(1);
        animateValue(awayWinProb, 0, awayPercent, 800);
        updateProgressBar('away-progress', result.probabilities.away_win);
    }
    
    // Show feature importance if available (Random Forest)
    if (result.feature_importance) {
        displayFeatureImportance(result.feature_importance);
    }
    
    // Show warning if present
    if (result.warning) {
        showAlert(result.warning, 'warning');
    }
    
    // Show result card with animation
    resultCard.classList.add('show');
    resultCard.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

/**
 * Animate number value
 */
function animateValue(element, start, end, duration) {
    const startTime = performance.now();
    const endValue = parseFloat(end);
    
    function update(currentTime) {
        const elapsed = currentTime - startTime;
        const progress = Math.min(elapsed / duration, 1);
        
        const current = start + (endValue - start) * easeOutCubic(progress);
        element.textContent = `${current.toFixed(1)}%`;
        
        if (progress < 1) {
            requestAnimationFrame(update);
        }
    }
    
    requestAnimationFrame(update);
}

/**
 * Easing function for animations
 */
function easeOutCubic(t) {
    return 1 - Math.pow(1 - t, 3);
}

/**
 * Update progress bar
 */
function updateProgressBar(id, value) {
    const progressBar = document.getElementById(id);
    if (progressBar) {
        setTimeout(() => {
            progressBar.style.width = `${value * 100}%`;
        }, 200);
    }
}

/**
 * Display feature importance
 */
function displayFeatureImportance(importance) {
    const container = document.getElementById('featureImportance');
    if (!container) return;
    
    container.innerHTML = '<h4>Feature Importance</h4>';
    
    // Sort features by importance
    const sortedFeatures = Object.entries(importance)
        .sort(([,a], [,b]) => b - a)
        .slice(0, 5); // Top 5 features
    
    sortedFeatures.forEach(([feature, value]) => {
        const item = document.createElement('div');
        item.className = 'feature-item';
        item.innerHTML = `
            <span class="feature-name">${feature}</span>
            <span class="feature-value">${(value * 100).toFixed(1)}%</span>
        `;
        container.appendChild(item);
    });
    
    container.style.display = 'block';
}

/**
 * Handle preset button clicks
 */
function handlePresetClick(e) {
    const presetName = e.target.dataset.preset || e.target.textContent.toLowerCase().replace(/\s+/g, '');
    const preset = presets[presetName];
    
    if (preset) {
        loadPreset(preset.data);
        showAlert(`Loaded ${preset.name}: ${preset.description}`, 'info');
    }
}

/**
 * Load preset data into form
 */
function loadPreset(data) {
    Object.entries(data).forEach(([key, value]) => {
        const input = document.getElementById(key);
        if (input) {
            input.value = value;
            // Trigger validation
            validateFormInput(input);
        }
    });
    
    // Add visual feedback
    const form = document.getElementById('predictionForm');
    if (form) {
        form.classList.add('preset-loaded');
        setTimeout(() => {
            form.classList.remove('preset-loaded');
        }, 1000);
    }
}

/**
 * Handle model change
 */
function handleModelChange(e) {
    currentModel = e.target.value;
    showModelInfo(currentModel);
}

/**
 * Handle model option click
 */
function handleModelOptionClick(e) {
    const modelName = e.currentTarget.dataset.model;
    if (modelName) {
        currentModel = modelName;
        
        // Update hidden input field
        const selectedModelInput = document.getElementById('selectedModel');
        if (selectedModelInput) {
            selectedModelInput.value = modelName;
        }
        
        // Update visual selection
        document.querySelectorAll('.model-option').forEach(opt => opt.classList.remove('active'));
        e.currentTarget.classList.add('active');
        
        showModelInfo(modelName);
    }
}

/**
 * Show model information
 */
function showModelInfo(modelName) {
    const info = {
        'Random Forest': 'Ensemble method that combines multiple decision trees. Generally provides the highest accuracy.',
        'Logistic Regression': 'Linear classification model. Fast and interpretable with good baseline performance.',
        'SVM': 'Support Vector Machine with RBF kernel. Good for complex decision boundaries.'
    };
    
    const message = info[modelName] || 'Machine learning model for match prediction.';
    
    // Show temporary info message
    showAlert(`Selected: ${modelName} - ${message}`, 'info', 3000);
}

/**
 * Validate form input
 */
function validateFormInput(input) {
    const value = parseFloat(input.value);
    const min = parseFloat(input.min);
    const max = parseFloat(input.max);
    
    let isValid = true;
    let message = '';
    
    if (isNaN(value)) {
        isValid = false;
        message = 'Please enter a valid number';
    } else if (value < min) {
        isValid = false;
        message = `Value must be at least ${min}`;
    } else if (value > max) {
        isValid = false;
        message = `Value must be at most ${max}`;
    }
    
    // Update input styling
    input.classList.toggle('invalid', !isValid);
    
    // Show/hide error message
    let errorMsg = input.parentElement.querySelector('.error-message');
    if (!isValid) {
        if (!errorMsg) {
            errorMsg = document.createElement('div');
            errorMsg.className = 'error-message';
            input.parentElement.appendChild(errorMsg);
        }
        errorMsg.textContent = message;
    } else if (errorMsg) {
        errorMsg.remove();
    }
    
    return isValid;
}

/**
 * Validate form data
 */
function validateFormData(data) {
    const requiredFields = [
        'Team1', 'Team2', 'Round', 'FTHG', 'FTAG', 
        'Home_Shots', 'Away_Shots', 'Home_Shots_On_Target', 'Away_Shots_On_Target',
        'Home_Possession', 'Away_Possession', 'Home_Fouls', 'Away_Fouls',
        'Home_Corners', 'Away_Corners', 'Home_Yellow_Cards', 'Away_Yellow_Cards',
        'Home_Red_Cards', 'Away_Red_Cards'
    ];
    const errors = [];
    
    // Check required fields
    requiredFields.forEach(field => {
        if (!data[field] && data[field] !== '0') {
            errors.push(`${field.replace('_', ' ')} is required`);
        }
    });
    
    // Validate numeric fields
    const numericFields = requiredFields.filter(f => f !== 'Team1' && f !== 'Team2');
    numericFields.forEach(field => {
        const value = parseFloat(data[field]);
        if (isNaN(value) || value < 0) {
            errors.push(`${field.replace('_', ' ')} must be a valid non-negative number`);
        }
    });
    
    // Logical validation
    if (parseFloat(data.Home_Shots_On_Target) > parseFloat(data.Home_Shots)) {
        errors.push('Home shots on target cannot exceed total home shots');
    }
    
    if (parseFloat(data.Away_Shots_On_Target) > parseFloat(data.Away_Shots)) {
        errors.push('Away shots on target cannot exceed total away shots');
    }
    
    // Possession should add up to 100%
    const homePoss = parseFloat(data.Home_Possession) || 0;
    const awayPoss = parseFloat(data.Away_Possession) || 0;
    if (Math.abs(homePoss + awayPoss - 100) > 5) {
        errors.push('Home and away possession should add up to approximately 100%');
    }
    
    // Teams should be different
    if (data.Team1 === data.Team2) {
        errors.push('Home and away teams must be different');
    }
    
    if (errors.length > 0) {
        showAlert(`Validation errors: ${errors.join(', ')}`, 'error');
        return false;
    }
    
    return true;
}

/**
 * Set default values for form inputs
 */
function setDefaultValues() {
    const defaults = {
        Team1: 'Arsenal', Team2: 'Chelsea', Round: 20,
        FTHG: 1, FTAG: 1, 
        Home_Shots: 12, Away_Shots: 12, 
        Home_Shots_On_Target: 5, Away_Shots_On_Target: 5,
        Home_Possession: 50, Away_Possession: 50,
        Home_Fouls: 10, Away_Fouls: 10,
        Home_Corners: 5, Away_Corners: 5,
        Home_Yellow_Cards: 2, Away_Yellow_Cards: 2,
        Home_Red_Cards: 0, Away_Red_Cards: 0
    };
    
    Object.entries(defaults).forEach(([key, value]) => {
        const input = document.getElementById(key);
        if (input && !input.value) {
            input.value = value;
        }
    });
}

/**
 * Show/hide loading state
 */
function showLoading(show) {
    const loading = document.getElementById('loading');
    const submitBtn = document.querySelector('#predictionForm button[type="submit"]');
    
    if (loading) {
        loading.classList.toggle('show', show);
    }
    
    if (submitBtn) {
        submitBtn.disabled = show;
        submitBtn.textContent = show ? '🔄 Predicting...' : 'Predict Match Outcome';
    }
}

/**
 * Hide results
 */
function hideResults() {
    const resultCard = document.getElementById('resultCard');
    if (resultCard) {
        resultCard.classList.remove('show');
    }
}

/**
 * Show alert message
 */
function showAlert(message, type = 'info', duration = 5000) {
    // Remove existing alerts
    document.querySelectorAll('.alert').forEach(alert => alert.remove());
    
    const alert = document.createElement('div');
    alert.className = `alert alert-${type}`;
    
    const icon = {
        success: '✅',
        warning: '⚠️',
        error: '❌',
        info: 'ℹ️'
    }[type] || 'ℹ️';
    
    alert.innerHTML = `
        <span>${icon}</span>
        <span>${message}</span>
        <button onclick="this.parentElement.remove()" style="margin-left: auto; background: none; border: none; color: inherit; cursor: pointer; font-size: 1.2rem;">&times;</button>
    `;
    
    // Insert at top of main content
    const container = document.querySelector('.container') || document.body;
    container.insertBefore(alert, container.firstChild);
    
    // Auto-remove after duration
    if (duration > 0) {
        setTimeout(() => {
            if (alert.parentElement) {
                alert.remove();
            }
        }, duration);
    }
}

/**
 * Add to prediction history
 */
function addToPredictionHistory(result, inputData) {
    const historyItem = {
        timestamp: new Date().toISOString(),
        model: result.model,
        prediction: result.prediction,
        confidence: result.confidence,
        probabilities: result.probabilities,
        input: inputData
    };
    
    predictionHistory.unshift(historyItem);
    
    // Keep only last 10 predictions
    if (predictionHistory.length > 10) {
        predictionHistory = predictionHistory.slice(0, 10);
    }
    
    // Update history display if present
    updateHistoryDisplay();
}

/**
 * Update history display
 */
function updateHistoryDisplay() {
    const historyContainer = document.getElementById('predictionHistory');
    if (!historyContainer || predictionHistory.length === 0) return;
    
    historyContainer.innerHTML = '<h3>Recent Predictions</h3>';
    
    predictionHistory.slice(0, 5).forEach((item, index) => {
        const historyItem = document.createElement('div');
        historyItem.className = 'history-item';
        historyItem.innerHTML = `
            <div class="history-prediction">${item.prediction}</div>
            <div class="history-model">${item.model}</div>
            <div class="history-confidence">${item.confidence.toFixed(1)}%</div>
            <div class="history-time">${new Date(item.timestamp).toLocaleTimeString()}</div>
        `;
        historyContainer.appendChild(historyItem);
    });
}

/**
 * Handle keyboard shortcuts
 */
function handleKeyboardShortcuts(e) {
    // Ctrl/Cmd + Enter to submit form
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
        const form = document.getElementById('predictionForm');
        if (form) {
            form.dispatchEvent(new Event('submit'));
        }
    }
    
    // Escape to hide results
    if (e.key === 'Escape') {
        hideResults();
    }
    
    // Number keys 1-3 for preset selection
    if (e.key >= '1' && e.key <= '3' && !e.target.matches('input')) {
        const presets = ['homeWin', 'balanced', 'awayWin'];
        const presetName = presets[parseInt(e.key) - 1];
        if (presets[presetName]) {
            loadPreset(presets[presetName].data);
        }
    }
}

/**
 * Utility function to format numbers
 */
function formatNumber(num, decimals = 1) {
    return parseFloat(num).toFixed(decimals);
}

/**
 * Utility function to capitalize text
 */
function capitalize(text) {
    return text.charAt(0).toUpperCase() + text.slice(1);
}

// Export functions for testing (if in Node.js environment)
if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        validateFormData,
        formatNumber,
        capitalize,
        presets
    };
}
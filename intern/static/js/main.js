// ==================== MAIN JAVASCRIPT ====================

document.addEventListener('DOMContentLoaded', function() {
    // Mobile Navigation Toggle
    const navToggle = document.getElementById('navToggle');
    const navMenu = document.querySelector('.nav-menu');
    
    if (navToggle) {
        navToggle.addEventListener('click', function() {
            navMenu.classList.toggle('active');
        });
    }
    
    // Close nav menu when clicking outside
    document.addEventListener('click', function(e) {
        if (!navToggle.contains(e.target) && !navMenu.contains(e.target)) {
            navMenu.classList.remove('active');
        }
    });
    
    // User Type Selector
    const userTypeOptions = document.querySelectorAll('.user-type-option');
    const userTypeInput = document.getElementById('userType');
    
    userTypeOptions.forEach(option => {
        option.addEventListener('click', function() {
            userTypeOptions.forEach(o => o.classList.remove('active'));
            this.classList.add('active');
            if (userTypeInput) {
                userTypeInput.value = this.dataset.type;
            }
            
            // Toggle form fields based on user type
            const studentFields = document.getElementById('studentFields');
            const companyFields = document.getElementById('companyFields');
            
            if (studentFields && companyFields) {
                if (this.dataset.type === 'student') {
                    studentFields.style.display = 'block';
                    companyFields.style.display = 'none';
                } else {
                    studentFields.style.display = 'none';
                    companyFields.style.display = 'block';
                }
            }
        });
    });
    
    // File Upload Display
    const fileInput = document.querySelector('input[type="file"]');
    const fileLabel = document.querySelector('.file-name');
    
    if (fileInput) {
        fileInput.addEventListener('change', function() {
            if (this.files.length > 0) {
                const fileName = this.files[0].name;
                if (fileLabel) {
                    fileLabel.textContent = fileName;
                }
            }
        });
    }
    
    // Auto-hide flash messages
    const flashMessages = document.querySelectorAll('.flash-message');
    flashMessages.forEach(message => {
        setTimeout(() => {
            message.style.animation = 'slideOut 0.3s ease';
            setTimeout(() => message.remove(), 300);
        }, 5000);
    });
    
    // Skills autocomplete
    const skillsInput = document.getElementById('skills');
    const suggestionsContainer = document.getElementById('skillsSuggestions');
    
    if (skillsInput && suggestionsContainer) {
        let debounceTimer;
        
        skillsInput.addEventListener('input', function() {
            clearTimeout(debounceTimer);
            const value = this.value;
            
            debounceTimer = setTimeout(() => {
                if (value.length > 0) {
                    fetchSkills(value);
                } else {
                    suggestionsContainer.innerHTML = '';
                    suggestionsContainer.style.display = 'none';
                }
            }, 300);
        });
        
        function fetchSkills(query) {
            fetch(`/api/skills/suggest?q=${encodeURIComponent(query)}`)
                .then(response => response.json())
                .then(data => {
                    if (data.suggestions && data.suggestions.length > 0) {
                        showSuggestions(data.suggestions);
                    } else {
                        suggestionsContainer.style.display = 'none';
                    }
                })
                .catch(err => console.error('Error fetching skills:', err));
        }
        
        function showSuggestions(suggestions) {
            suggestionsContainer.innerHTML = suggestions.map(skill => 
                `<div class="suggestion-item" data-skill="${skill}">${skill}</div>`
            ).join('');
            suggestionsContainer.style.display = 'block';
            
            // Add click handlers to suggestions
            document.querySelectorAll('.suggestion-item').forEach(item => {
                item.addEventListener('click', function() {
                    const currentSkills = skillsInput.value.split(',').map(s => s.trim()).filter(s => s);
                    const newSkill = this.dataset.skill;
                    
                    if (!currentSkills.includes(newSkill)) {
                        currentSkills.push(newSkill);
                        skillsInput.value = currentSkills.join(', ');
                    }
                    
                    suggestionsContainer.style.display = 'none';
                });
            });
        }
        
        // Hide suggestions when clicking outside
        document.addEventListener('click', function(e) {
            if (!skillsInput.contains(e.target) && !suggestionsContainer.contains(e.target)) {
                suggestionsContainer.style.display = 'none';
            }
        });
    }
    
    // Form validation
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            const requiredFields = form.querySelectorAll('[required]');
            let isValid = true;
            
            requiredFields.forEach(field => {
                if (!field.value.trim()) {
                    isValid = false;
                    field.classList.add('error');
                } else {
                    field.classList.remove('error');
                }
            });
            
            if (!isValid) {
                e.preventDefault();
                alert('Please fill in all required fields.');
            }
        });
    });
    
    // Confirm dangerous actions
    const confirmActions = document.querySelectorAll('[data-confirm]');
    confirmActions.forEach(action => {
        action.addEventListener('click', function(e) {
            const message = this.dataset.confirm;
            if (!confirm(message)) {
                e.preventDefault();
            }
        });
    });
    
    // Animate numbers
    const statNumbers = document.querySelectorAll('.stat-number, .mini-stat-value');
    
    function animateNumber(element) {
        const target = parseInt(element.textContent);
        const duration = 1500;
        const step = target / (duration / 16);
        let current = 0;
        
        const timer = setInterval(() => {
            current += step;
            if (current >= target) {
                element.textContent = target;
                clearInterval(timer);
            } else {
                element.textContent = Math.floor(current);
            }
        }, 16);
    }
    
    // Intersection Observer for number animation
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                animateNumber(entry.target);
                observer.unobserve(entry.target);
            }
        });
    }, { threshold: 0.5 });
    
    statNumbers.forEach(num => observer.observe(num));
    
    // Filter functionality
    const filterInputs = document.querySelectorAll('.filter-input');
    filterInputs.forEach(input => {
        input.addEventListener('change', function() {
            applyFilters();
        });
    });
    
    function applyFilters() {
        const params = new URLSearchParams();
        
        filterInputs.forEach(input => {
            if (input.value) {
                params.set(input.name, input.value);
            }
        });
        
        window.location.search = params.toString();
    }
    
    // Table row click
    const tableRows = document.querySelectorAll('.table tbody tr[data-href]');
    tableRows.forEach(row => {
        row.style.cursor = 'pointer';
        row.addEventListener('click', function() {
            window.location.href = this.dataset.href;
        });
    });
    
    // Match score visualization
    const matchScores = document.querySelectorAll('.match-score-value');
    matchScores.forEach(score => {
        const value = parseFloat(score.textContent);
        const circle = score.closest('.score-circle');
        
        if (value >= 70) {
            circle.classList.add('score-high');
        } else if (value >= 40) {
            circle.classList.add('score-medium');
        } else {
            circle.classList.add('score-low');
        }
    });
    
    // Skill tags interaction
    const skillTags = document.querySelectorAll('.skill-tag');
    skillTags.forEach(tag => {
        tag.addEventListener('click', function() {
            const skill = this.textContent.trim();
            const searchInput = document.querySelector('input[name="skill"]');
            if (searchInput) {
                searchInput.value = skill;
                searchInput.form.submit();
            }
        });
    });
    
    // Status update via AJAX
    const statusSelects = document.querySelectorAll('.status-select');
    statusSelects.forEach(select => {
        select.addEventListener('change', function() {
            const applicationId = this.dataset.applicationId;
            const status = this.value;
            
            const form = document.createElement('form');
            form.method = 'POST';
            form.action = `/company/application/${applicationId}/update`;
            
            const statusInput = document.createElement('input');
            statusInput.type = 'hidden';
            statusInput.name = 'status';
            statusInput.value = status;
            
            form.appendChild(statusInput);
            document.body.appendChild(form);
            form.submit();
        });
    });
    
    // Smooth scroll for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
    
    // Print resume functionality
    const printButtons = document.querySelectorAll('.print-resume');
    printButtons.forEach(btn => {
        btn.addEventListener('click', function() {
            window.print();
        });
    });
    
    // Copy to clipboard
    const copyButtons = document.querySelectorAll('.copy-btn');
    copyButtons.forEach(btn => {
        btn.addEventListener('click', function() {
            const text = this.dataset.copy;
            navigator.clipboard.writeText(text).then(() => {
                alert('Copied to clipboard!');
            });
        });
    });
    
    // Dynamic deadline countdown
    const deadlines = document.querySelectorAll('.deadline-countdown');
    deadlines.forEach(deadline => {
        const targetDate = new Date(deadline.dataset.date);
        
        function updateCountdown() {
            const now = new Date();
            const diff = targetDate - now;
            
            if (diff <= 0) {
                deadline.textContent = 'Deadline passed';
                return;
            }
            
            const days = Math.floor(diff / (1000 * 60 * 60 * 24));
            const hours = Math.floor((diff % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60));
            
            deadline.textContent = `${days}d ${hours}h remaining`;
        }
        
        updateCountdown();
        setInterval(updateCountdown, 60000);
    });
});

// Add CSS for animations
const style = document.createElement('style');
style.textContent = `
    @keyframes slideOut {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(100%);
            opacity: 0;
        }
    }
    
    .suggestion-item {
        padding: 0.5rem 1rem;
        cursor: pointer;
        transition: background 0.2s;
    }
    
    .suggestion-item:hover {
        background: #f1f5f9;
    }
    
    #skillsSuggestions {
        position: absolute;
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
        z-index: 1000;
        max-height: 200px;
        overflow-y: auto;
    }
    
    .error {
        border-color: #ef4444 !important;
    }
`;
document.head.appendChild(style);

/**
 * ============================================
 * Digital Public Asset Framework
 * Custom JavaScript Functions
 * ============================================
 */

// ============================================
// 1. GLOBAL CONFIGURATION
// ============================================

const AppConfig = {
    API_BASE_URL: '/api',
    REFRESH_INTERVAL: 30000, // 30 seconds
    ANIMATION_DURATION: 300,
    TOAST_DURATION: 5000,
    MAX_RETRIES: 3,
    DEBOUNCE_DELAY: 300
};

// ============================================
// 2. UTILITY FUNCTIONS
// ============================================

/**
 * Debounce function to limit function calls
 */
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

/**
 * Throttle function to limit function execution rate
 */
function throttle(func, limit) {
    let inThrottle;
    return function(...args) {
        if (!inThrottle) {
            func.apply(this, args);
            inThrottle = true;
            setTimeout(() => inThrottle = false, limit);
        }
    };
}

/**
 * Format number with commas
 */
function formatNumber(num) {
    return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ",");
}

/**
 * Format currency in Indian Rupees
 */
function formatCurrency(amount, inCrores = false) {
    if (inCrores) {
        return `₹${(amount / 10000000).toFixed(2)} Cr`;
    }
    return `₹${formatNumber(amount.toFixed(2))}`;
}

/**
 * Format date to readable format
 */
function formatDate(dateString, includeTime = false) {
    const date = new Date(dateString);
    const options = {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
    };
    
    if (includeTime) {
        options.hour = '2-digit';
        options.minute = '2-digit';
    }
    
    return date.toLocaleDateString('en-IN', options);
}

/**
 * Copy text to clipboard
 */
function copyToClipboard(text) {
    if (navigator.clipboard) {
        navigator.clipboard.writeText(text).then(() => {
            showToast('Copied to clipboard!', 'success');
        }).catch(err => {
            console.error('Failed to copy:', err);
            fallbackCopyToClipboard(text);
        });
    } else {
        fallbackCopyToClipboard(text);
    }
}

/**
 * Fallback copy method for older browsers
 */
function fallbackCopyToClipboard(text) {
    const textArea = document.createElement('textarea');
    textArea.value = text;
    textArea.style.position = 'fixed';
    textArea.style.left = '-999999px';
    document.body.appendChild(textArea);
    textArea.select();
    
    try {
        document.execCommand('copy');
        showToast('Copied to clipboard!', 'success');
    } catch (err) {
        console.error('Failed to copy:', err);
        showToast('Failed to copy', 'error');
    }
    
    document.body.removeChild(textArea);
}

/**
 * Truncate text with ellipsis
 */
function truncateText(text, maxLength) {
    if (text.length <= maxLength) return text;
    return text.substr(0, maxLength) + '...';
}

/**
 * Generate random ID
 */
function generateId(prefix = 'id') {
    return `${prefix}_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
}

// ============================================
// 3. TOAST NOTIFICATIONS
// ============================================

/**
 * Show toast notification
 */
function showToast(message, type = 'info', duration = AppConfig.TOAST_DURATION) {
    const toastContainer = getOrCreateToastContainer();
    
    const toast = document.createElement('div');
    toast.className = `toast-notification toast-${type} fade-in`;
    toast.innerHTML = `
        <div class="toast-content">
            <i class="fas fa-${getToastIcon(type)} toast-icon"></i>
            <span class="toast-message">${message}</span>
            <button class="toast-close" onclick="this.parentElement.parentElement.remove()">
                <i class="fas fa-times"></i>
            </button>
        </div>
        <div class="toast-progress"></div>
    `;
    
    toastContainer.appendChild(toast);
    
    // Animate progress bar
    const progressBar = toast.querySelector('.toast-progress');
    progressBar.style.animation = `toastProgress ${duration}ms linear`;
    
    // Auto remove
    setTimeout(() => {
        toast.classList.add('fade-out');
        setTimeout(() => toast.remove(), 300);
    }, duration);
}

/**
 * Get or create toast container
 */
function getOrCreateToastContainer() {
    let container = document.getElementById('toast-container');
    if (!container) {
        container = document.createElement('div');
        container.id = 'toast-container';
        container.className = 'toast-container';
        document.body.appendChild(container);
    }
    return container;
}

/**
 * Get icon for toast type
 */
function getToastIcon(type) {
    const icons = {
        success: 'check-circle',
        error: 'exclamation-circle',
        warning: 'exclamation-triangle',
        info: 'info-circle'
    };
    return icons[type] || 'info-circle';
}

// ============================================
// 4. MODAL FUNCTIONS
// ============================================

/**
 * Show confirmation modal
 */
function showConfirmModal(title, message, onConfirm, onCancel) {
    const modalId = generateId('confirm-modal');
    const modalHtml = `
        <div class="modal fade" id="${modalId}" tabindex="-1">
            <div class="modal-dialog modal-dialog-centered">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title">
                            <i class="fas fa-question-circle text-warning me-2"></i>
                            ${title}
                        </h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                    </div>
                    <div class="modal-body">
                        <p>${message}</p>
                    </div>
                    <div class="modal-footer">
                        <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">
                            Cancel
                        </button>
                        <button type="button" class="btn btn-primary" id="${modalId}-confirm">
                            Confirm
                        </button>
                    </div>
                </div>
            </div>
        </div>
    `;
    
    document.body.insertAdjacentHTML('beforeend', modalHtml);
    
    const modalElement = document.getElementById(modalId);
    const modal = new bootstrap.Modal(modalElement);
    
    document.getElementById(`${modalId}-confirm`).addEventListener('click', () => {
        modal.hide();
        if (onConfirm) onConfirm();
    });
    
    modalElement.addEventListener('hidden.bs.modal', () => {
        modalElement.remove();
        if (onCancel) onCancel();
    });
    
    modal.show();
}

// ============================================
// 5. BLOCKCHAIN FUNCTIONS
// ============================================

/**
 * Verify blockchain integrity
 */
async function verifyBlockchain() {
    try {
        const response = await fetch(`${AppConfig.API_BASE_URL}/blockchain/verify`);
        const data = await response.json();
        return data;
    } catch (error) {
        console.error('Blockchain verification error:', error);
        return { valid: false, message: 'Verification failed' };
    }
}

/**
 * Get blockchain statistics
 */
async function getBlockchainStats() {
    try {
        const response = await fetch(`${AppConfig.API_BASE_URL}/statistics`);
        const data = await response.json();
        return data;
    } catch (error) {
        console.error('Stats fetch error:', error);
        return null;
    }
}

/**
 * Fetch transaction details
 */
async function getTransactionDetails(transactionId) {
    try {
        const response = await fetch(`${AppConfig.API_BASE_URL}/transactions/${transactionId}`);
        const data = await response.json();
        return data;
    } catch (error) {
        console.error('Transaction fetch error:', error);
        return null;
    }
}

/**
 * Update transaction status
 */
async function updateTransactionStatus(transactionId, newStatus) {
    try {
        const response = await fetch(
            `${AppConfig.API_BASE_URL}/transactions/${transactionId}/status`,
            {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ status: newStatus })
            }
        );
        return await response.json();
    } catch (error) {
        console.error('Status update error:', error);
        return null;
    }
}

// ============================================
// 6. ANIMATION HELPERS
// ============================================

/**
 * Animate number counting
 */
function animateNumber(element, start, end, duration) {
    const range = end - start;
    const increment = end > start ? 1 : -1;
    const stepTime = Math.abs(Math.floor(duration / range));
    let current = start;
    
    const timer = setInterval(() => {
        current += increment;
        element.textContent = formatNumber(current);
        
        if (current === end) {
            clearInterval(timer);
        }
    }, stepTime);
}

/**
 * Scroll to element smoothly
 */
function scrollToElement(elementId, offset = 100) {
    const element = document.getElementById(elementId);
    if (element) {
        const elementPosition = element.getBoundingClientRect().top;
        const offsetPosition = elementPosition + window.pageYOffset - offset;
        
        window.scrollTo({
            top: offsetPosition,
            behavior: 'smooth'
        });
    }
}

/**
 * Add loading state to button
 */
function setButtonLoading(button, isLoading) {
    if (isLoading) {
        button.disabled = true;
        button.dataset.originalText = button.innerHTML;
        button.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Loading...';
    } else {
        button.disabled = false;
        button.innerHTML = button.dataset.originalText || button.innerHTML;
    }
}

// ============================================
// 7. FORM VALIDATION
// ============================================

/**
 * Validate form field
 */
function validateField(field, rules) {
    const value = field.value.trim();
    const errors = [];
    
    if (rules.required && !value) {
        errors.push('This field is required');
    }
    
    if (rules.minLength && value.length < rules.minLength) {
        errors.push(`Minimum length is ${rules.minLength} characters`);
    }
    
    if (rules.maxLength && value.length > rules.maxLength) {
        errors.push(`Maximum length is ${rules.maxLength} characters`);
    }
    
    if (rules.pattern && !rules.pattern.test(value)) {
        errors.push(rules.patternMessage || 'Invalid format');
    }
    
    if (rules.min && parseFloat(value) < rules.min) {
        errors.push(`Minimum value is ${rules.min}`);
    }
    
    if (rules.max && parseFloat(value) > rules.max) {
        errors.push(`Maximum value is ${rules.max}`);
    }
    
    return errors;
}

/**
 * Show field error
 */
function showFieldError(field, message) {
    const errorElement = document.createElement('div');
    errorElement.className = 'invalid-feedback d-block';
    errorElement.textContent = message;
    
    field.classList.add('is-invalid');
    
    // Remove existing error
    const existingError = field.parentElement.querySelector('.invalid-feedback');
    if (existingError) {
        existingError.remove();
    }
    
    field.parentElement.appendChild(errorElement);
}

/**
 * Clear field error
 */
function clearFieldError(field) {
    field.classList.remove('is-invalid');
    const errorElement = field.parentElement.querySelector('.invalid-feedback');
    if (errorElement) {
        errorElement.remove();
    }
}

// ============================================
// 8. DATA TABLE HELPERS
// ============================================

/**
 * Sort table by column
 */
function sortTable(tableId, columnIndex, ascending = true) {
    const table = document.getElementById(tableId);
    const tbody = table.querySelector('tbody');
    const rows = Array.from(tbody.querySelectorAll('tr'));
    
    rows.sort((a, b) => {
        const aValue = a.cells[columnIndex].textContent.trim();
        const bValue = b.cells[columnIndex].textContent.trim();
        
        const comparison = aValue.localeCompare(bValue, undefined, { numeric: true });
        return ascending ? comparison : -comparison;
    });
    
    rows.forEach(row => tbody.appendChild(row));
}

/**
 * Filter table rows
 */
function filterTable(tableId, searchTerm) {
    const table = document.getElementById(tableId);
    const rows = table.querySelectorAll('tbody tr');
    const term = searchTerm.toLowerCase();
    
    rows.forEach(row => {
        const text = row.textContent.toLowerCase();
        row.style.display = text.includes(term) ? '' : 'none';
    });
}

// ============================================
// 9. LOCAL STORAGE HELPERS
// ============================================

/**
 * Save to local storage
 */
function saveToLocalStorage(key, value) {
    try {
        localStorage.setItem(key, JSON.stringify(value));
        return true;
    } catch (error) {
        console.error('LocalStorage save error:', error);
        return false;
    }
}

/**
 * Load from local storage
 */
function loadFromLocalStorage(key, defaultValue = null) {
    try {
        const item = localStorage.getItem(key);
        return item ? JSON.parse(item) : defaultValue;
    } catch (error) {
        console.error('LocalStorage load error:', error);
        return defaultValue;
    }
}

/**
 * Remove from local storage
 */
function removeFromLocalStorage(key) {
    try {
        localStorage.removeItem(key);
        return true;
    } catch (error) {
        console.error('LocalStorage remove error:', error);
        return false;
    }
}

// ============================================
// 10. BLOCKCHAIN VISUALIZATION
// ============================================

/**
 * Create blockchain visualization
 */
function renderBlockchain(blocks, containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;
    
    container.innerHTML = '';
    
    blocks.forEach((block, index) => {
        const blockElement = document.createElement('div');
        blockElement.className = 'blockchain-block fade-in';
        blockElement.style.animationDelay = `${index * 0.1}s`;
        blockElement.innerHTML = `
            <div class="block-header">
                <strong>Block ${block.index}</strong>
            </div>
            <div class="block-body">
                <small>Hash:</small>
                <code>${truncateText(block.hash, 16)}</code>
                <small class="d-block mt-2">Time:</small>
                <span>${formatDate(block.timestamp, true)}</span>
            </div>
        `;
        
        blockElement.addEventListener('click', () => {
            showBlockDetails(block);
        });
        
        container.appendChild(blockElement);
        
        if (index < blocks.length - 1) {
            const connector = document.createElement('div');
            connector.className = 'chain-connector';
            connector.innerHTML = '<i class="fas fa-arrow-right"></i>';
            container.appendChild(connector);
        }
    });
}

/**
 * Show block details in modal
 */
function showBlockDetails(block) {
    const modalId = generateId('block-modal');
    const modalHtml = `
        <div class="modal fade" id="${modalId}" tabindex="-1">
            <div class="modal-dialog modal-lg">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title">
                            <i class="fas fa-cube text-primary me-2"></i>
                            Block #${block.index}
                        </h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                    </div>
                    <div class="modal-body">
                        <div class="row g-3">
                            <div class="col-12">
                                <strong>Hash:</strong>
                                <div class="input-group mt-2">
                                    <input type="text" class="form-control" value="${block.hash}" readonly>
                                    <button class="btn btn-outline-secondary" onclick="copyToClipboard('${block.hash}')">
                                        <i class="fas fa-copy"></i>
                                    </button>
                                </div>
                            </div>
                            <div class="col-12">
                                <strong>Previous Hash:</strong>
                                <div class="input-group mt-2">
                                    <input type="text" class="form-control" value="${block.previous_hash}" readonly>
                                    <button class="btn btn-outline-secondary" onclick="copyToClipboard('${block.previous_hash}')">
                                        <i class="fas fa-copy"></i>
                                    </button>
                                </div>
                            </div>
                            <div class="col-md-6">
                                <strong>Timestamp:</strong>
                                <p class="mb-0">${formatDate(block.timestamp, true)}</p>
                            </div>
                            <div class="col-md-6">
                                <strong>Nonce:</strong>
                                <p class="mb-0">${block.nonce}</p>
                            </div>
                            <div class="col-12">
                                <strong>Data:</strong>
                                <pre class="bg-light p-3 rounded mt-2"><code>${JSON.stringify(block.data, null, 2)}</code></pre>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    `;
    
    document.body.insertAdjacentHTML('beforeend', modalHtml);
    const modal = new bootstrap.Modal(document.getElementById(modalId));
    modal.show();
    
    document.getElementById(modalId).addEventListener('hidden.bs.modal', function() {
        this.remove();
    });
}

// ============================================
// 11. EXPORT FUNCTIONS
// ============================================

/**
 * Export table to CSV
 */
function exportTableToCSV(tableId, filename = 'export.csv') {
    const table = document.getElementById(tableId);
    const rows = table.querySelectorAll('tr');
    const csv = [];
    
    rows.forEach(row => {
        const cols = row.querySelectorAll('td, th');
        const rowData = Array.from(cols).map(col => {
            return '"' + col.textContent.replace(/"/g, '""') + '"';
        });
        csv.push(rowData.join(','));
    });
    
    const csvContent = csv.join('\n');
    downloadFile(csvContent, filename, 'text/csv');
}

/**
 * Download file
 */
function downloadFile(content, filename, mimeType) {
    const blob = new Blob([content], { type: mimeType });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
}

// ============================================
// 12. INITIALIZATION
// ============================================

/**
 * Initialize custom JavaScript
 */
document.addEventListener('DOMContentLoaded', function() {
    console.log('Digital Public Asset Framework - Custom JS Loaded');
    
    // Initialize tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    // Initialize popovers
    const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });
    
    // Add smooth scrolling to all anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            const href = this.getAttribute('href');
            if (href !== '#' && href !== '#!') {
                e.preventDefault();
                const targetId = href.substring(1);
                scrollToElement(targetId);
            }
        });
    });
    
    // Add copy functionality to code blocks
    document.querySelectorAll('pre code').forEach(block => {
        const button = document.createElement('button');
        button.className = 'btn btn-sm btn-outline-secondary copy-code-btn';
        button.innerHTML = '<i class="fas fa-copy"></i>';
        button.onclick = () => copyToClipboard(block.textContent);
        block.parentElement.style.position = 'relative';
        block.parentElement.appendChild(button);
    });
});

// ============================================
// 13. EXPOSE GLOBAL API
// ============================================

window.BlockchainApp = {
    // Configuration
    config: AppConfig,
    
    // Utilities
    debounce,
    throttle,
    formatNumber,
    formatCurrency,
    formatDate,
    copyToClipboard,
    truncateText,
    generateId,
    
    // UI Functions
    showToast,
    showConfirmModal,
    setButtonLoading,
    scrollToElement,
    animateNumber,
    
    // Blockchain Functions
    verifyBlockchain,
    getBlockchainStats,
    getTransactionDetails,
    updateTransactionStatus,
    renderBlockchain,
    
    // Form Functions
    validateField,
    showFieldError,
    clearFieldError,
    
    // Table Functions
    sortTable,
    filterTable,
    
    // Storage Functions
    saveToLocalStorage,
    loadFromLocalStorage,
    removeFromLocalStorage,
    
    // Export Functions
    exportTableToCSV
};

console.log('BlockchainApp API ready:', Object.keys(window.BlockchainApp));

// ============================================
// END OF CUSTOM JAVASCRIPT
// ============================================
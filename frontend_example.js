// Frontend JavaScript with proper error handling for Dog-Cat API Platform

// API Configuration
const API_BASE_URL = 'http://localhost:8000';

// Utility function for safe JSON parsing
async function safeJsonParse(response) {
    try {
        const contentType = response.headers.get('content-type');
        if (!contentType || !contentType.includes('application/json')) {
            throw new Error('Response is not JSON');
        }
        
        const text = await response.text();
        if (!text) {
            throw new Error('Empty response from server');
        }
        
        return JSON.parse(text);
    } catch (error) {
        console.error('JSON parsing error:', error);
        throw new Error(`Invalid JSON response: ${error.message}`);
    }
}

// Generic API call function with proper error handling
async function apiCall(endpoint, options = {}) {
    try {
        console.log(`Making API call to: ${API_BASE_URL}${endpoint}`);
        
        const response = await fetch(`${API_BASE_URL}${endpoint}`, {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            ...options
        });

        console.log(`Response status: ${response.status}`);
        console.log(`Response headers:`, Object.fromEntries(response.headers.entries()));

        // Always try to parse JSON, even for error responses
        const data = await safeJsonParse(response);
        
        // Handle different status codes
        if (response.ok) {
            return { success: true, data, status: response.status };
        } else {
            throw new Error(data.detail || `HTTP ${response.status}: ${response.statusText}`);
        }
        
    } catch (error) {
        console.error(`API call failed for ${endpoint}:`, error);
        return { 
            success: false, 
            error: error.message,
            status: response?.status || 0
        };
    }
}

// Login function
async function login(email, password) {
    console.log('Attempting login for:', email);
    
    const result = await apiCall('/auth/login', {
        method: 'POST',
        body: JSON.stringify({ email, password })
    });

    if (result.success) {
        console.log('Login successful:', result.data);
        // Store token securely
        localStorage.setItem('access_token', result.data.access_token);
        localStorage.setItem('user', JSON.stringify(result.data.user));
        return result.data;
    } else {
        console.error('Login failed:', result.error);
        throw new Error(result.error || 'Login failed');
    }
}

// Register function
async function register(name, email, password) {
    console.log('Attempting registration for:', email);
    
    const result = await apiCall('/auth/register', {
        method: 'POST',
        body: JSON.stringify({ name, email, password })
    });

    if (result.success) {
        console.log('Registration successful:', result.data);
        // Store token securely
        localStorage.setItem('access_token', result.data.access_token);
        localStorage.setItem('user', JSON.stringify(result.data.user));
        return result.data;
    } else {
        console.error('Registration failed:', result.error);
        throw new Error(result.error || 'Registration failed');
    }
}

// Get current user
async function getCurrentUser() {
    const token = localStorage.getItem('access_token');
    if (!token) {
        throw new Error('No authentication token found');
    }

    const result = await apiCall('/auth/me', {
        headers: {
            'Authorization': `Bearer ${token}`
        }
    });

    if (result.success) {
        return result.data;
    } else {
        // Clear invalid token
        localStorage.removeItem('access_token');
        localStorage.removeItem('user');
        throw new Error(result.error || 'Invalid token');
    }
}

// Logout function
function logout() {
    console.log('Logging out...');
    localStorage.removeItem('access_token');
    localStorage.removeItem('user');
    window.location.href = '/login';
}

// Example usage in HTML/JavaScript context:

// Login form handler
async function handleLogin(event) {
    event.preventDefault();
    
    const email = document.getElementById('email').value;
    const password = document.getElementById('password').value;
    const errorDiv = document.getElementById('error');
    const loadingDiv = document.getElementById('loading');
    
    try {
        // Show loading state
        loadingDiv.style.display = 'block';
        errorDiv.style.display = 'none';
        
        // Attempt login
        const result = await login(email, password);
        
        // Redirect on success
        window.location.href = '/dashboard';
        
    } catch (error) {
        // Show error message
        errorDiv.textContent = error.message;
        errorDiv.style.display = 'block';
    } finally {
        // Hide loading state
        loadingDiv.style.display = 'none';
    }
}

// Registration form handler
async function handleRegister(event) {
    event.preventDefault();
    
    const name = document.getElementById('name').value;
    const email = document.getElementById('email').value;
    const password = document.getElementById('password').value;
    const errorDiv = document.getElementById('error');
    const loadingDiv = document.getElementById('loading');
    
    try {
        // Show loading state
        loadingDiv.style.display = 'block';
        errorDiv.style.display = 'none';
        
        // Validate inputs
        if (password.length < 6) {
            throw new Error('Password must be at least 6 characters');
        }
        
        // Attempt registration
        const result = await register(name, email, password);
        
        // Redirect on success
        window.location.href = '/dashboard';
        
    } catch (error) {
        // Show error message
        errorDiv.textContent = error.message;
        errorDiv.style.display = 'block';
    } finally {
        // Hide loading state
        loadingDiv.style.display = 'none';
    }
}

// Check authentication status on page load
async function checkAuth() {
    const token = localStorage.getItem('access_token');
    if (token) {
        try {
            const user = await getCurrentUser();
            console.log('User is authenticated:', user);
            return user;
        } catch (error) {
            console.log('Token is invalid:', error.message);
            return null;
        }
    }
    return null;
}

// Export functions for use in other modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        login,
        register,
        getCurrentUser,
        logout,
        apiCall,
        checkAuth
    };
}

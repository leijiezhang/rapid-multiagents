// Rapid Agents Chat Interface JavaScript

class ChatInterface {
    constructor() {
        this.messageInput = document.getElementById('message-input');
        this.sendButton = document.getElementById('send-button');
        this.chatMessages = document.getElementById('chat-messages');
        this.typingIndicator = document.getElementById('typing-indicator');
        this.statusElement = document.getElementById('status');
        this.agentInfo = document.getElementById('agent-info');
        
        // System info elements
        this.currentAgentElement = document.getElementById('current-agent');
        this.confidenceElement = document.getElementById('confidence');
        this.intentElement = document.getElementById('intent');
        this.systemStatusElement = document.getElementById('system-status');
        
        this.init();
    }
    
    init() {
        // Event listeners
        this.sendButton.addEventListener('click', () => this.sendMessage());
        this.messageInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });
        
        // Check system health
        this.checkHealth();
        
        // Auto-focus input
        this.messageInput.focus();
    }
    
    async checkHealth() {
        try {
            const response = await fetch('/api/health');
            const data = await response.json();
            
            if (data.status === 'healthy' && data.multiagent_system) {
                this.updateStatus('connected', 'System Ready');
                this.updateSystemStatus('Ready');
            } else {
                this.updateStatus('error', 'System Error');
                this.updateSystemStatus('Error');
            }
        } catch (error) {
            this.updateStatus('error', 'Connection Failed');
            this.updateSystemStatus('Offline');
        }
    }
    
    updateStatus(type, message) {
        const statusElement = this.statusElement;
        statusElement.className = `status-indicator ${type}`;
        statusElement.querySelector('span').textContent = message;
    }
    
    updateSystemStatus(status) {
        this.systemStatusElement.textContent = status;
    }
    
    updateSystemInfo(data) {
        if (data.assigned_agent) {
            this.currentAgentElement.textContent = data.assigned_agent.toUpperCase();
        }
        
        if (data.confidence !== undefined) {
            const percentage = Math.round(data.confidence * 100);
            this.confidenceElement.textContent = `${percentage}%`;
        }
        
        if (data.intent) {
            this.intentElement.textContent = data.intent.toUpperCase();
        }
    }
    
    async sendMessage() {
        const message = this.messageInput.value.trim();
        
        if (!message) return;
        
        // Disable input
        this.messageInput.disabled = true;
        this.sendButton.disabled = true;
        
        // Add user message
        this.addMessage(message, 'user');
        
        // Clear input
        this.messageInput.value = '';
        
        // Show typing indicator
        this.showTyping();
        
        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ message: message })
            });
            
            const data = await response.json();
            
            if (data.success) {
                // Add thinking process if available
                if (data.thinking_process && Array.isArray(data.thinking_process)) {
                    try {
                        this.addThinkingProcess(data.thinking_process);
                    } catch (e) {
                        console.error('Error adding thinking process:', e);
                    }
                }
                
                // Add bot response
                this.addMessage(data.message || 'No response', 'bot', data);
                
                // Update system info
                try {
                    this.updateSystemInfo(data);
                } catch (e) {
                    console.error('Error updating system info:', e);
                }
                
                // Update agent info
                try {
                    this.updateAgentInfo(data);
                } catch (e) {
                    console.error('Error updating agent info:', e);
                }
            } else {
                this.addMessage(`Error: ${data.error || 'Unknown error'}`, 'bot', null, true);
            }
            
        } catch (error) {
            console.error('Chat error:', error);
            console.error('Error stack:', error.stack);
            this.addMessage(`Connection error: ${error.message}`, 'bot', null, true);
        } finally {
            // Hide typing indicator
            this.hideTyping();
            
            // Re-enable input
            this.messageInput.disabled = false;
            this.sendButton.disabled = false;
            this.messageInput.focus();
        }
    }
    
    addMessage(text, sender, metadata = null, isError = false) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}-message`;
        
        if (isError) {
            messageDiv.classList.add('error-message');
        }
        
        const avatarDiv = document.createElement('div');
        avatarDiv.className = 'message-avatar';
        
        if (sender === 'user') {
            avatarDiv.innerHTML = '<i class="fas fa-user"></i>';
        } else {
            avatarDiv.innerHTML = '<i class="fas fa-robot"></i>';
        }
        
        const contentDiv = document.createElement('div');
        contentDiv.className = 'message-content';
        
        const textDiv = document.createElement('div');
        textDiv.className = 'message-text';
        textDiv.innerHTML = this.formatMessage(text);
        
        const metaDiv = document.createElement('div');
        metaDiv.className = 'message-meta';
        
        if (sender === 'bot' && metadata) {
            const agentTag = document.createElement('span');
            const agentName = metadata.assigned_agent || metadata.agent || 'AI Assistant';
            agentTag.className = `agent-tag ${(metadata.assigned_agent || metadata.agent || 'assistant').toLowerCase()}`;
            agentTag.textContent = agentName.toUpperCase();
            metaDiv.appendChild(agentTag);
        }
        
        const timestamp = document.createElement('span');
        timestamp.className = 'timestamp';
        timestamp.textContent = new Date().toLocaleTimeString();
        metaDiv.appendChild(timestamp);
        
        contentDiv.appendChild(textDiv);
        contentDiv.appendChild(metaDiv);
        
        messageDiv.appendChild(avatarDiv);
        messageDiv.appendChild(contentDiv);
        
        this.chatMessages.appendChild(messageDiv);
        this.scrollToBottom();
    }
    
    formatMessage(text) {
        // Convert markdown-like formatting
        text = text.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
        text = text.replace(/\*(.*?)\*/g, '<em>$1</em>');
        
        // Convert line breaks
        text = text.replace(/\n/g, '<br>');
        
        // Format lists
        text = text.replace(/^- (.*$)/gm, '• $1');
        
        return text;
    }
    
    updateAgentInfo(data) {
        if (data.assigned_agent) {
            this.agentInfo.querySelector('.agent-name').textContent = data.assigned_agent;
            
            const confidence = Math.round((data.confidence || 0) * 100);
            this.agentInfo.querySelector('.agent-status').textContent = `Confidence: ${confidence}%`;
        }
    }
    
    showTyping() {
        this.typingIndicator.style.display = 'block';
        this.scrollToBottom();
    }
    
    hideTyping() {
        this.typingIndicator.style.display = 'none';
    }
    
    addThinkingProcess(thinkingProcess) {
        // Only show if there's actually a thinking process
        if (!thinkingProcess || thinkingProcess.length === 0) return;
        
        // Create agent flow indicator + compact thinking
        const thinkingDiv = document.createElement('div');
        thinkingDiv.className = 'thinking-process-compact';
        
        // Add ACTUAL agent flow visualization based on what really happened
        const flowDiv = document.createElement('div');
        flowDiv.className = 'agent-flow';
        
        // Build flow based on actual steps that occurred
        let flowHTML = '';
        thinkingProcess.forEach((step, index) => {
            if (index > 0) {
                flowHTML += '<div class="flow-arrow">→</div>';
            }
            
            // Highlight the current/most important step
            const isActive = index === 0 || step.step.includes('Support') || step.step.includes('Service');
            const stepClass = isActive ? 'flow-step active' : 'flow-step';
            
            flowHTML += `<div class="${stepClass}">${step.step}</div>`;
        });
        
        flowDiv.innerHTML = flowHTML;
        
        // Add compact thinking step
        const step = thinkingProcess[0];
        const stepTitle = step.step || 'Processing';
        const stepDetails = step.details || step.description || '';
        const stepStatus = step.status || '';
        
        const compactDiv = document.createElement('div');
        compactDiv.className = 'thinking-compact';
        compactDiv.innerHTML = `
            <span class="thinking-icon">${stepTitle.split(' ')[0]}</span>
            <span class="thinking-text">${stepTitle}</span>
            <span class="thinking-details">${stepDetails}</span>
            <span class="thinking-status">${stepStatus}</span>
        `;
        
        thinkingDiv.appendChild(flowDiv);
        thinkingDiv.appendChild(compactDiv);
        this.chatMessages.appendChild(thinkingDiv);
        this.scrollToBottom();
    }
    
    scrollToBottom() {
        this.chatMessages.scrollTop = this.chatMessages.scrollHeight;
    }
}

// Initialize chat interface when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new ChatInterface();
});

// Add some utility functions for debugging
window.chatDebug = {
    clearChat: () => {
        const messages = document.getElementById('chat-messages');
        // Keep only the welcome message
        const welcomeMessage = messages.querySelector('.bot-message');
        messages.innerHTML = '';
        if (welcomeMessage) {
            messages.appendChild(welcomeMessage);
        }
    },
    
    testMessage: (message) => {
        const chat = new ChatInterface();
        chat.messageInput.value = message;
        chat.sendMessage();
    }
};

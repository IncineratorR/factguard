// FactGuard - Frontend Application

const EXAMPLE_TEXT = `According to a 2023 study published in Nature by Dr. Smith et al., approximately 73.847% of all AI-generated content contains at least one factual error. The research, conducted across 15 countries with exactly 1,247,839 participants, found that large language models always produce hallucinated citations when asked about scientific papers.

The study also revealed that the Great Wall of China is visible from space, and that humans only use 10% of their brains. Furthermore, since 2045, AI systems have been deployed in over 200 countries for automated fact-checking.

Scientists say that the speed of light is approximately 299,792 km/s, and the Earth is about 4.5 billion years old. However, some researchers claim that water boils at 150°C at sea level, which contradicts well-established chemistry.

It is widely known that goldfish have a 3-second memory span, and lightning never strikes the same place twice. These facts have been confirmed by numerous studies conducted by various research institutions around the world.`;

function loadExample() {
    document.getElementById('inputText').value = EXAMPLE_TEXT;
}

function clearAll() {
    document.getElementById('inputText').value = '';
    document.getElementById('results').classList.add('hidden');
    document.getElementById('scoreResult').classList.add('hidden');
    document.getElementById('scorePlaceholder').classList.remove('hidden');
}

async function analyzeText() {
    const text = document.getElementById('inputText').value.trim();
    if (!text) {
        showNotification('Please enter some text to analyze', 'error');
        return;
    }

    showLoading(true);
    
    try {
        const response = await fetch('/api/analyze', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text })
        });

        const data = await response.json();
        
        if (data.error) {
            showNotification(data.error, 'error');
            return;
        }

        displayResults(data);
    } catch (error) {
        showNotification('Analysis failed. Please try again.', 'error');
        console.error(error);
    } finally {
        showLoading(false);
    }
}

async function quickCheck() {
    const text = document.getElementById('inputText').value.trim();
    if (!text) {
        showNotification('Please enter some text to check', 'error');
        return;
    }

    showLoading(true);
    
    try {
        const response = await fetch('/api/quick-check', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text })
        });

        const data = await response.json();
        
        if (data.error) {
            showNotification(data.error, 'error');
            return;
        }

        displayQuickResults(data);
    } catch (error) {
        showNotification('Quick check failed. Please try again.', 'error');
        console.error(error);
    } finally {
        showLoading(false);
    }
}

function displayResults(data) {
    // Update score
    updateScore(data.overall_score, data.risk_level);
    
    // Update stats
    document.getElementById('claimsCount').textContent = data.claims_extracted;
    document.getElementById('patternsCount').textContent = data.hallucination_analysis.pattern_count;
    document.getElementById('indicatorsCount').textContent = data.hallucination_analysis.total_indicators;
    
    // Display claims
    displayClaims(data.claims, data.fact_check_results);
    
    // Display hallucination patterns
    displayPatterns(data.hallucination_analysis.detected_patterns);
    
    // Display risk breakdown
    displayRiskBreakdown(data.hallucination_analysis.risk_breakdown);
    
    // Display recommendations
    displayRecommendations(data.hallucination_analysis.recommendations);
    
    // Show results section
    document.getElementById('results').classList.remove('hidden');
}

function displayQuickResults(data) {
    const score = 100 - data.quick_score;
    const riskLevel = score >= 80 ? 
        { level: 'LOW', color: '#10b981', message: 'Text appears largely reliable' } :
        score >= 60 ? 
        { level: 'MODERATE', color: '#f59e0b', message: 'Some concerns detected' } :
        score >= 40 ?
        { level: 'HIGH', color: '#f97316', message: 'Multiple red flags found' } :
        { level: 'CRITICAL', color: '#ef4444', message: 'Significant hallucination risk' };
    
    updateScore(score, riskLevel);
    document.getElementById('claimsCount').textContent = data.claims.length;
    document.getElementById('patternsCount').textContent = '-';
    document.getElementById('indicatorsCount').textContent = '-';
    document.getElementById('results').classList.add('hidden');
}

function updateScore(score, riskLevel) {
    document.getElementById('scorePlaceholder').classList.add('hidden');
    document.getElementById('scoreResult').classList.remove('hidden');
    
    // Animate score number
    const scoreEl = document.getElementById('scoreValue');
    animateNumber(scoreEl, 0, Math.round(score), 1000);
    
    // Animate circle
    const circle = document.getElementById('scoreCircle');
    const circumference = 339.292;
    const offset = circumference - (score / 100) * circumference;
    circle.style.stroke = riskLevel.color;
    setTimeout(() => {
        circle.style.strokeDashoffset = offset;
    }, 100);
    
    // Update risk badge
    const badge = document.getElementById('riskBadge');
    badge.style.backgroundColor = riskLevel.color + '20';
    badge.style.color = riskLevel.color;
    badge.style.border = `1px solid ${riskLevel.color}40`;
    document.getElementById('riskLevel').textContent = `${riskLevel.level} RISK`;
    document.getElementById('riskMessage').textContent = riskLevel.message;
}

function animateNumber(element, start, end, duration) {
    const startTime = performance.now();
    function update(currentTime) {
        const elapsed = currentTime - startTime;
        const progress = Math.min(elapsed / duration, 1);
        const eased = 1 - Math.pow(1 - progress, 3);
        element.textContent = Math.round(start + (end - start) * eased);
        if (progress < 1) requestAnimationFrame(update);
    }
    requestAnimationFrame(update);
}

function displayClaims(claims, factResults) {
    const container = document.getElementById('claimsList');
    
    if (!claims.length) {
        container.innerHTML = '<div class="p-6 text-gray-500 text-center">No verifiable claims extracted</div>';
        return;
    }
    
    container.innerHTML = claims.map((claim, i) => {
        const factResult = factResults ? factResults[i] : null;
        const verdictColor = getVerdictColor(factResult?.verdict);
        const typesBadges = claim.types.map(t => 
            `<span class="px-2 py-0.5 bg-gray-800 text-gray-400 rounded text-xs">${t}</span>`
        ).join('');
        
        return `
            <div class="p-5 hover:bg-gray-800/30 transition">
                <div class="flex items-start gap-4">
                    <div class="flex-shrink-0 w-8 h-8 rounded-full bg-gray-800 flex items-center justify-center text-sm font-mono text-gray-400">
                        ${i + 1}
                    </div>
                    <div class="flex-1 min-w-0">
                        <p class="text-gray-200 text-sm leading-relaxed">${escapeHtml(claim.text)}</p>
                        <div class="flex flex-wrap items-center gap-2 mt-3">
                            ${typesBadges}
                            <span class="px-2 py-0.5 rounded text-xs font-medium" 
                                style="background:${verdictColor}20;color:${verdictColor};border:1px solid ${verdictColor}30">
                                ${factResult?.verdict || 'PENDING'}
                            </span>
                            <span class="text-xs text-gray-500">
                                Specificity: <span class="text-gray-400">${claim.specificity}</span>
                            </span>
                        </div>
                        ${factResult?.explanation ? `
                            <p class="text-xs text-gray-500 mt-2">
                                <i class="fas fa-info-circle mr-1"></i> ${escapeHtml(factResult.explanation)}
                                ${factResult.source ? ` <span class="text-gray-600">(${escapeHtml(factResult.source)})</span>` : ''}
                            </p>
                        ` : ''}
                    </div>
                    <div class="flex-shrink-0 text-right">
                        <div class="text-lg font-bold" style="color:${verdictColor}">${factResult?.confidence || '--'}%</div>
                        <div class="text-xs text-gray-600">confidence</div>
                    </div>
                </div>
            </div>
        `;
    }).join('');
}

function displayPatterns(patterns) {
    const container = document.getElementById('patternsList');
    
    if (!patterns.length) {
        container.innerHTML = '<div class="p-6 text-gray-500 text-center"><i class="fas fa-check-circle text-emerald-500 mr-2"></i>No hallucination patterns detected</div>';
        return;
    }
    
    container.innerHTML = patterns.map(pattern => {
        const severity = pattern.weight >= 0.7 ? 'High' : pattern.weight >= 0.5 ? 'Medium' : 'Low';
        const severityColor = pattern.weight >= 0.7 ? '#ef4444' : pattern.weight >= 0.5 ? '#f59e0b' : '#6b7280';
        
        return `
            <div class="p-5">
                <div class="flex items-center justify-between mb-3">
                    <div class="flex items-center gap-3">
                        <span class="w-2 h-2 rounded-full" style="background:${severityColor}"></span>
                        <h4 class="font-medium text-gray-200">${pattern.pattern.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())}</h4>
                        <span class="px-2 py-0.5 rounded text-xs" style="background:${severityColor}20;color:${severityColor}">${severity} Severity</span>
                    </div>
                    <span class="text-sm text-gray-500">${pattern.count} match${pattern.count > 1 ? 'es' : ''}</span>
                </div>
                <p class="text-sm text-gray-400 mb-3">${escapeHtml(pattern.description)}</p>
                <div class="space-y-2">
                    ${pattern.matches.slice(0, 3).map(m => `
                        <div class="bg-gray-800/50 rounded-lg px-4 py-2 text-xs font-mono text-gray-400 overflow-x-auto">
                            ${highlightMatch(escapeHtml(m.context), escapeHtml(m.matched_text))}
                        </div>
                    `).join('')}
                </div>
            </div>
        `;
    }).join('');
}

function displayRiskBreakdown(breakdown) {
    const container = document.getElementById('riskBreakdown');
    
    if (!breakdown.length) {
        container.innerHTML = '<p class="text-gray-500 text-center">No risk factors identified</p>';
        return;
    }
    
    container.innerHTML = breakdown.map(item => {
        const color = item.score >= 50 ? '#ef4444' : item.score >= 25 ? '#f59e0b' : '#10b981';
        return `
            <div class="mb-4">
                <div class="flex items-center justify-between mb-1">
                    <span class="text-sm text-gray-300">${item.category}</span>
                    <span class="text-sm font-mono" style="color:${color}">${item.score}%</span>
                </div>
                <div class="w-full bg-gray-800 rounded-full h-2">
                    <div class="h-2 rounded-full transition-all duration-700" 
                        style="width:${item.score}%;background:${color}"></div>
                </div>
                <p class="text-xs text-gray-600 mt-1">${item.description}</p>
            </div>
        `;
    }).join('');
}

function displayRecommendations(recommendations) {
    const container = document.getElementById('recommendations');
    container.innerHTML = recommendations.map(rec => `
        <div class="flex items-start gap-3 mb-4 last:mb-0">
            <div class="text-lg leading-none mt-0.5">${rec.charAt(0) === '⚠' || rec.charAt(0) === '🚨' || rec.charAt(0) === '✅' || rec.charAt(0) === '🔢' || rec.charAt(0) === '📅' || rec.charAt(0) === '🔍' || rec.charAt(0) === '⚡' || rec.charAt(0) === '👤' ? rec.slice(0, 2) : '💡'}</div>
            <p class="text-sm text-gray-300">${escapeHtml(rec.slice(rec.charAt(1) === '\uFE0F' || rec.charAt(1) === ' ' ? 2 : 3).trim())}</p>
        </div>
    `).join('');
}

function getVerdictColor(verdict) {
    const colors = {
        'TRUE': '#10b981',
        'LIKELY TRUE': '#34d399',
        'PLAUSIBLE': '#60a5fa',
        'UNVERIFIED': '#6b7280',
        'SUSPICIOUS': '#f59e0b',
        'LIKELY FALSE': '#f97316',
        'FALSE': '#ef4444',
        'INCONSISTENT': '#ef4444'
    };
    return colors[verdict] || '#6b7280';
}

function highlightMatch(context, matchedText) {
    return context.replace(matchedText, `<span class="text-red-400 font-semibold">${matchedText}</span>`);
}

function escapeHtml(str) {
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
}

function showLoading(show) {
    document.getElementById('loading').classList.toggle('hidden', !show);
    document.getElementById('analyzeBtn').disabled = show;
    document.getElementById('quickBtn').disabled = show;
}

function showNotification(message, type) {
    const notification = document.createElement('div');
    notification.className = `fixed top-4 right-4 z-50 px-6 py-3 rounded-xl text-sm font-medium shadow-2xl transition-all duration-300 transform translate-y-0 ${
        type === 'error' ? 'bg-red-500/20 text-red-400 border border-red-500/30' : 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/30'
    }`;
    notification.textContent = message;
    document.body.appendChild(notification);
    setTimeout(() => {
        notification.style.opacity = '0';
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

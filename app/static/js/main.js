/* ==========================================
   DevShowcase Javascript Interactions
   ========================================== */

document.addEventListener('DOMContentLoaded', () => {
    // 1. User Profile Menu Dropdown (Desktop)
    const userTrigger = document.querySelector('.user-trigger');
    const userDropdown = document.querySelector('.user-dropdown');

    if (userTrigger && userDropdown) {
        userTrigger.addEventListener('click', (e) => {
            e.stopPropagation();
            userDropdown.classList.toggle('show');
        });

        // Close dropdown when clicking outside
        document.addEventListener('click', (e) => {
            if (!userTrigger.contains(e.target) && !userDropdown.contains(e.target)) {
                userDropdown.classList.remove('show');
            }
        });
    }

    // 2. Mobile Navigation Toggle Menu
    const menuToggle = document.querySelector('.mobile-menu-toggle');
    const mobileMenu = document.querySelector('.mobile-nav-menu');

    if (menuToggle && mobileMenu) {
        menuToggle.addEventListener('click', (e) => {
            e.stopPropagation();
            mobileMenu.classList.toggle('show');
            const icon = menuToggle.querySelector('i');
            if (mobileMenu.classList.contains('show')) {
                icon.className = 'fa-solid fa-xmark';
            } else {
                icon.className = 'fa-solid fa-bars';
            }
        });

        // Close mobile menu on body click
        document.addEventListener('click', (e) => {
            if (!menuToggle.contains(e.target) && !mobileMenu.contains(e.target)) {
                mobileMenu.classList.remove('show');
                const icon = menuToggle.querySelector('i');
                if (icon) icon.className = 'fa-solid fa-bars';
            }
        });
    }

    // 3. Auto-dismiss Flash Messages
    const flashMessages = document.querySelectorAll('.flash-message');
    flashMessages.forEach((msg) => {
        // Automatically dismiss after 5 seconds
        setTimeout(() => {
            msg.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
            msg.style.opacity = '0';
            msg.style.transform = 'translateX(50px)';
            setTimeout(() => {
                msg.remove();
            }, 500);
        }, 5000);
    });

    // 4. Tab Panel Switcher (Dashboard)
    const tabButtons = document.querySelectorAll('.tab-btn');
    const tabPanels = document.querySelectorAll('.tab-panel');

    if (tabButtons.length > 0 && tabPanels.length > 0) {
        tabButtons.forEach((btn) => {
            btn.addEventListener('click', () => {
                // Remove active classes
                tabButtons.forEach(b => b.classList.remove('active'));
                tabPanels.forEach(p => p.classList.remove('active'));

                // Add active classes
                btn.classList.add('active');
                const targetId = btn.getAttribute('data-target');
                const targetPanel = document.getElementById(targetId);
                if (targetPanel) {
                    targetPanel.classList.add('active');
                }
            });
        });
    }

    // 5. AJAX for Like & Bookmark Buttons
    const setupAjaxAction = (btnSelector, urlPath, activeClass, countSelector) => {
        const buttons = document.querySelectorAll(btnSelector);
        
        buttons.forEach((btn) => {
            btn.addEventListener('click', async (e) => {
                e.preventDefault();
                e.stopPropagation();
                
                const projectId = btn.getAttribute('data-project-id');
                if (!projectId) return;

                try {
                    btn.disabled = true; // Prevent multiple clicks
                    
                    const response = await fetch(`/project/${projectId}/${urlPath}`, {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                            'X-Requested-With': 'XMLHttpRequest'
                        }
                    });

                    // Check if redirect to login was triggered
                    if (response.status === 401 || response.redirected || response.headers.get('content-type')?.includes('text/html')) {
                        // User is unauthorized/not logged in, redirect to login page
                        const currentPath = window.location.pathname;
                        window.location.href = `/login?next=${encodeURIComponent(currentPath)}`;
                        return;
                    }

                    if (response.ok) {
                        const data = await response.json();
                        
                        // Toggle active state
                        const isActive = data[activeClass];
                        if (isActive) {
                            btn.classList.add('active');
                        } else {
                            btn.classList.remove('active');
                        }

                        // Update counts
                        const countEl = btn.querySelector(countSelector);
                        if (countEl) {
                            countEl.textContent = data[`${urlPath}s_count`] !== undefined ? data[`${urlPath}s_count`] : data[`${urlPath}_count`];
                        }
                    } else {
                        console.error(`Error toggling action: ${response.statusText}`);
                    }
                } catch (err) {
                    console.error('Network error during like/bookmark toggle:', err);
                } finally {
                    btn.disabled = false;
                }
            });
        });
    };

    // Initialize likes toggle binding
    setupAjaxAction('.like-btn', 'like', 'liked', '.count');
    // Initialize bookmarks toggle binding
    setupAjaxAction('.bookmark-btn', 'bookmark', 'bookmarked', '.count');
});

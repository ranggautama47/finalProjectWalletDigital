document.addEventListener('DOMContentLoaded', function() {
            // Ambil elemen-elemen yang diperlukan
            const receiverInput = document.getElementById('receiverUsername');
            const amountInput = document.getElementById('transferAmount');
            const amountButtons = document.querySelectorAll('.amount-btn');
            const submitBtn = document.getElementById('submitBtn');
            const usernameError = document.getElementById('usernameError');
            const searchResults = document.getElementById('searchResults');
            const currentBalanceSpan = document.getElementById('currentBalance');
            const recentUsersList = document.getElementById('recentUsersList');

            const users = SERVER_USERS.map(u => ({
                username: u.username,
                fullname: u.username,
                avatar: u.username.substring(0, 2).toUpperCase()
            }));

            const recentUsers = users.slice(0, 3);

            // Ambil balance dari server (jika ada)
            const rawBalance = parseInt(currentBalanceSpan.dataset.balance || '0');
            currentBalanceSpan.textContent = rawBalance.toLocaleString('id-ID');

            // Render recent users
            function renderRecentUsers() {
                recentUsersList.innerHTML = '';
                recentUsers.forEach(user => {
                    const userBadge = document.createElement('div');
                    userBadge.className = 'user-badge';
                    userBadge.innerHTML = `
                        <i class="fas fa-user-circle"></i>
                        <span>@${user.username}</span>
                    `;
                    userBadge.addEventListener('click', () => {
                        receiverInput.value = user.username;
                        validateUsername(user.username);
                    });
                    recentUsersList.appendChild(userBadge);
                });
            }

            // Search users
            function searchUsers(query) {
                if (query.length < 2) {
                    searchResults.classList.remove('show');
                    return;
                }

                const results = users.filter(user =>
                    user.username.toLowerCase().includes(query.toLowerCase()) ||
                    user.fullname.toLowerCase().includes(query.toLowerCase())
                );

                if (results.length > 0) {
                    searchResults.innerHTML = '';
                    results.forEach(user => {
                        const item = document.createElement('div');
                        item.className = 'search-result-item';
                        item.innerHTML = `
                            <div class="result-avatar">${user.avatar}</div>
                            <div class="result-info">
                                <div class="result-name">${user.fullname}</div>
                                <div class="result-username">@${user.username}</div>
                            </div>
                        `;
                        item.addEventListener('click', () => {
                            receiverInput.value = user.username;
                            searchResults.classList.remove('show');
                            validateUsername(user.username);
                        });
                        searchResults.appendChild(item);
                    });
                    searchResults.classList.add('show');
                } else {
                    searchResults.innerHTML = '<div class="search-result-item">No users found</div>';
                    searchResults.classList.add('show');
                }
            }

            // Validate username
            function validateUsername(username) {
                const userExists = users.some(u => u.username === username);
                if (username && !userExists) {
                    usernameError.style.display = 'flex';
                    return false;
                } else {
                    usernameError.style.display = 'none';
                    return true;
                }
            }

            // Validate amount
            function validateAmount(amount) {
                const numAmount = parseInt(amount);
                const balance = parseInt(currentBalanceSpan.textContent.replace(/\./g, ''));

                if (isNaN(numAmount) || numAmount < 1000) {
                    return { valid: false, message: 'Minimum transfer is Rp 1.000' };
                }
                if (numAmount > 10000000) {
                    return { valid: false, message: 'Maximum transfer is Rp 10.000.000' };
                }
                if (numAmount > balance) {
                    return { valid: false, message: 'Insufficient balance' };
                }
                return { valid: true };
            }

            // Update submit button
            function updateSubmitButton() {
                const username = receiverInput.value;
                const amount = amountInput.value;

                const isUsernameValid = username && validateUsername(username);
                const amountValidation = validateAmount(amount);

                if (isUsernameValid && amountValidation.valid) {
                    submitBtn.disabled = false;
                } else {
                    submitBtn.disabled = true;
                }
            }

            // Event listeners untuk username input
            receiverInput.addEventListener('input', function() {
                searchUsers(this.value);
                validateUsername(this.value);
                updateSubmitButton();
            });

            // Sembunyikan search results saat klik di luar
            document.addEventListener('click', function(e) {
                if (!receiverInput.contains(e.target) && !searchResults.contains(e.target)) {
                    searchResults.classList.remove('show');
                }
            });

            // Event listeners untuk amount input
            amountInput.addEventListener('input', function() {
                amountButtons.forEach(btn => btn.classList.remove('active'));
                const validation = validateAmount(this.value);
                if (!validation.valid) {
                    // Tampilkan pesan error (opsional)
                }
                updateSubmitButton();
            });

            // Event listeners untuk quick amount buttons
            amountButtons.forEach(button => {
                button.addEventListener('click', function() {
                    amountButtons.forEach(btn => btn.classList.remove('active'));
                    this.classList.add('active');

                    const amount = this.dataset.amount;
                    amountInput.value = amount;
                    updateSubmitButton();
                });
            });

            // Form submission
            document.getElementById('transferForm').addEventListener('submit', function(e) {
                const amount = amountInput.value;
                const validation = validateAmount(amount);

                if (!validation.valid) {
                    e.preventDefault();
                    alert(validation.message);
                    return;
                }

                // Tampilkan loading
                submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Processing...';
                submitBtn.disabled = true;
            });

            // Prevent negative numbers
            amountInput.addEventListener('keydown', function(e) {
                if (e.key === '-' || e.key === 'e') {
                    e.preventDefault();
                }
            });

            // Initial render
            renderRecentUsers();
            updateSubmitButton();
        });

function filterTransactions(type) {
            const rows = document.querySelectorAll('#transactionsTable tbody tr');
            const filterButtons = document.querySelectorAll('.filter-btn');

            // Update active button
            filterButtons.forEach(btn => {
                btn.classList.remove('active');
                if(btn.textContent.toLowerCase().includes(type) || (type === 'all' && btn.textContent.includes('All'))) {
                    btn.classList.add('active');
                }
            });

            // Filter rows
            rows.forEach(row => {
                if(type === 'all') {
                    row.style.display = '';
                } else {
                    const rowType = row.getAttribute('data-type');
                    if(rowType === type) {
                        row.style.display = '';
                    } else {
                        row.style.display = 'none';
                    }
                }
            });
        }

        function searchTransactions() {
            const searchTerm = document.getElementById('searchInput').value.toLowerCase();
            const rows = document.querySelectorAll('#transactionsTable tbody tr');

            rows.forEach(row => {
                const text = row.textContent.toLowerCase();
                if(text.includes(searchTerm)) {
                    row.style.display = '';
                } else {
                    row.style.display = 'none';
                }
            });
        }

        // Enter key for search
      const searchInput = document.getElementById('searchInput');

        if (searchInput) {
            searchInput.addEventListener('keyup', function(e) {
                if(e.key === 'Enter') {
                    searchTransactions();
                }
            });
        }

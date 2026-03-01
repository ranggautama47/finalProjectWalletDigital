// =============================
// QUICK AMOUNT BUTTON
// =============================
function setAmount(amount) {
    const amountInput = document.querySelector('input[name="amount"]');
    amountInput.value = amount;
}


// =============================
// CATEGORY PREVIEW
// =============================
const categorySelect = document.getElementById('categorySelect');
const categoryPreview = document.getElementById('categoryPreview');
const categoryIcon = document.getElementById('categoryIcon');
const categoryName = document.getElementById('categoryName');

const iconMap = {
    'Belanja': { icon: 'fa-shopping-cart', class: 'icon-belanja' },
    'Transportasi': { icon: 'fa-bus', class: 'icon-transportasi' },
    'Tagihan': { icon: 'fa-file-invoice', class: 'icon-tagihan' },
    'Lainnya': { icon: 'fa-ellipsis-h', class: 'icon-lainnya' }
};

if (categorySelect) {
    categorySelect.addEventListener('change', function () {
        const selected = this.value;

        if (selected && iconMap[selected]) {
            const iconData = iconMap[selected];

            categoryIcon.innerHTML = `<i class="fas ${iconData.icon}"></i>`;
            categoryIcon.className = `category-icon ${iconData.class}`;
            categoryName.textContent = selected;

            categoryPreview.style.display = 'block';
        } else {
            categoryPreview.style.display = 'none';
        }
    });
}


// =============================
// FORM VALIDATION
// =============================
const paymentForm = document.getElementById('paymentForm');

if (paymentForm) {
    paymentForm.addEventListener('submit', function (e) {

        const amountInput = document.querySelector('input[name="amount"]');
        const amount = parseInt(amountInput.value);
        const balanceEl = document.getElementById('balanceDisplay');
        const balance = parseInt(balanceEl?.dataset.balance || 0);
        
        // Validasi kosong / NaN
        if (!amount || isNaN(amount)) {
            e.preventDefault();
            alert('Please enter a valid amount.');
            return;
        }

        // Minimum 1000
        if (amount < 1000) {
            e.preventDefault();
            alert('Minimum payment is Rp 1.000');
            return;
        }

        // Balance check
        if (amount > balance) {
            e.preventDefault();
            alert('Insufficient balance! Please top up first.');
            return;
        }

        // Disable button biar tidak double submit
        const submitBtn = document.querySelector('.submit-btn');
        submitBtn.disabled = true;
        submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Processing...';
    });
}


// =============================
// FORMAT INPUT (HANYA ANGKA)
// =============================
const amountField = document.querySelector('input[name="amount"]');

if (amountField) {
    amountField.addEventListener('input', function () {
        let value = this.value.replace(/\D/g, '');
        this.value = value;
    });
}

 document.addEventListener('DOMContentLoaded', function() {
            // Ambil elemen-elemen yang diperlukan
            const amountButtons = document.querySelectorAll('.amount-btn');
            const customInput = document.getElementById('customAmount');
            const submitBtn = document.getElementById('submitBtn');
            const minAmountWarning = document.getElementById('minAmountWarning');
            const currentBalanceSpan = document.getElementById('currentBalance');

          

            // Fungsi untuk format rupiah
            function formatRupiah(amount) {
                return new Intl.NumberFormat('id-ID').format(amount);
            }

            // Fungsi untuk validasi amount
            function validateAmount(amount) {
                const numAmount = parseInt(amount);
                if (isNaN(numAmount) || numAmount < 10000) {
                    return false;
                }
                return true;
            }

            // Fungsi untuk update status tombol submit
            function updateSubmitButton() {
                const amount = customInput.value;
                const isValid = validateAmount(amount);

                if (isValid) {
                    submitBtn.disabled = false;
                    minAmountWarning.style.display = 'none';
                } else {
                    submitBtn.disabled = true;
                    if (amount && parseInt(amount) < 10000) {
                        minAmountWarning.style.display = 'flex';
                    } else {
                        minAmountWarning.style.display = 'none';
                    }
                }
            }

            // Fungsi untuk handle klik tombol nominal
            amountButtons.forEach(button => {
                button.addEventListener('click', function() {
                    // Hapus class active dari semua button
                    amountButtons.forEach(btn => btn.classList.remove('active'));

                    // Tambah class active ke button yang diklik
                    this.classList.add('active');

                    // Ambil nilai amount dari data-amount
                    const amount = this.dataset.amount;

                    // Set value ke input custom
                    customInput.value = amount;

                    // Trigger event input untuk validasi
                    customInput.dispatchEvent(new Event('input'));
                });
            });

            // Fungsi untuk handle input custom
            customInput.addEventListener('input', function() {
                // Hapus active class dari semua quick amount buttons
                amountButtons.forEach(btn => btn.classList.remove('active'));

                // Validasi dan update submit button
                updateSubmitButton();
            });

            // Validasi saat form disubmit
            document.getElementById('topupForm').addEventListener('submit', function(e) {
                const amount = customInput.value;

                if (!validateAmount(amount)) {
                    e.preventDefault();
                    alert('Minimum top up amount is Rp 10.000');
                    return;
                }

                if (parseInt(amount) > 10000000) {
                    e.preventDefault();
                    alert('Maximum top up amount is Rp 10.000.000');
                    return;
                }

                // Tampilkan loading
                submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Processing...';
                submitBtn.disabled = true;
            });

            // Initial validation
            updateSubmitButton();

            // Format angka saat input kehilangan fokus
            customInput.addEventListener('blur', function() {
                if (this.value) {
                    // Hanya untuk display, value asli tetap angka
                    const numValue = parseInt(this.value);
                    if (!isNaN(numValue) && numValue >= 1000) {
                        // Tidak perlu diubah value-nya, hanya untuk validasi
                    }
                }
            });

            // Prevent negative numbers dan karakter non-angka
            customInput.addEventListener('keydown', function(e) {
                // Izinkan backspace, delete, tab, escape, enter, dan navigasi
                if ([46, 8, 9, 27, 13].includes(e.keyCode) ||
                    // Izinkan Ctrl+A
                    (e.keyCode === 65 && e.ctrlKey === true) ||
                    // Izinkan home, end, left, right
                    (e.keyCode >= 35 && e.keyCode <= 39)) {
                    return;
                }

                // Cegah jika bukan angka
                if ((e.keyCode < 48 || e.keyCode > 57) && (e.keyCode < 96 || e.keyCode > 105)) {
                    e.preventDefault();
                }
            });

            // Tambahkan efek ripple saat klik tombol nominal
            amountButtons.forEach(button => {
                button.addEventListener('mousedown', function(e) {
                    const rect = this.getBoundingClientRect();
                    const x = e.clientX - rect.left;
                    const y = e.clientY - rect.top;

                    const ripple = document.createElement('span');
                    ripple.style.position = 'absolute';
                    ripple.style.width = '0';
                    ripple.style.height = '0';
                    ripple.style.backgroundColor = 'rgba(255, 255, 255, 0.5)';
                    ripple.style.borderRadius = '50%';
                    ripple.style.transform = 'translate(-50%, -50%)';
                    ripple.style.left = x + 'px';
                    ripple.style.top = y + 'px';
                    ripple.style.transition = 'all 0.5s ease';
                    ripple.style.pointerEvents = 'none';

                    this.style.position = 'relative';
                    this.style.overflow = 'hidden';

                    this.appendChild(ripple);

                    setTimeout(() => {
                        ripple.style.width = '300px';
                        ripple.style.height = '300px';
                        ripple.style.opacity = '0';
                    }, 0);

                    setTimeout(() => {
                        ripple.remove();
                    }, 500);
                });
            });
        });

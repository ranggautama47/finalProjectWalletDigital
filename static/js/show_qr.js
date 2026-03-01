// Timer Countdown
        function startTimer(duration, display) {
            var timer = duration, minutes, seconds;
            var interval = setInterval(function () {
                minutes = parseInt(timer / 60, 10);
                seconds = parseInt(timer % 60, 10);

                minutes = minutes < 10 ? "0" + minutes : minutes;
                seconds = seconds < 10 ? "0" + seconds : seconds;

                display.textContent = minutes + ":" + seconds;

                if (--timer < 0) {
                    clearInterval(interval);
                    display.textContent = "Expired";
                    document.querySelector('.qr-image').style.opacity = '0.5';
                    document.querySelector('.confirm-btn').disabled = true;
                    document.querySelector('.confirm-btn').style.opacity = '0.5';
                    document.querySelector('.confirm-btn').style.cursor = 'not-allowed';
                }
            }, 1000);
        }

        window.onload = function () {
            // Start 5 minutes timer
            var fiveMinutes = 60 * 5,
                display = document.querySelector('#timer');
            startTimer(fiveMinutes, display);
        };

        // Show loading on confirm
        function showLoading() {
            document.getElementById('loadingOverlay').style.display = 'flex';
        }

        // Prevent double submit
        document.getElementById('confirmForm').addEventListener('submit', function() {
            document.querySelector('.confirm-btn').disabled = true;
        });

        // Copy QR code (optional feature)
        function copyQR() {
            // This would require additional implementation
            alert('QR Code copied to clipboard!');
        }

        // Download QR code
        function downloadQR() {
            const link = document.createElement('a');
            link.download = 'qris-' + QR_IMAGE_TOKEN + '.png';
            link.href = document.querySelector('.qr-image').src;
            link.click();
        }

        // Add download button (optional)
        const downloadBtn = document.createElement('button');
        downloadBtn.innerHTML = '<i class="fas fa-download"></i> Download QR';
        downloadBtn.className = 'cancel-btn';
        downloadBtn.style.marginTop = '10px';
        downloadBtn.style.borderColor = '#667eea';
        downloadBtn.style.color = '#667eea';
        downloadBtn.onclick = downloadQR;
        document.querySelector('.qr-card').appendChild(downloadBtn);

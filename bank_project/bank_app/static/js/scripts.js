// Form validation for PIN change
document.addEventListener('DOMContentLoaded', function() {
    const pinForm = document.getElementById('pin-change-form');
    if (pinForm) {
        pinForm.addEventListener('submit', function(e) {
            const newPin = document.getElementById('id_new_pin').value;
            const confirmPin = document.getElementById('id_confirm_pin').value;
            
            if (newPin !== confirmPin) {
                e.preventDefault();
                alert('PINs do not match!');
            }
            
            if (newPin.length !== 4 || !/^\d+$/.test(newPin)) {
                e.preventDefault();
                alert('PIN must be 4 digits!');
            }
        });
    }
    
    // Add animation to transaction items
    const transactionItems = document.querySelectorAll('.list-group-item');
    transactionItems.forEach((item, index) => {
        item.style.animationDelay = `${index * 0.1}s`;
        item.classList.add('animate__animated', 'animate__fadeIn');
    });
});
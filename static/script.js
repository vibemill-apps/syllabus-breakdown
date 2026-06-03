document.addEventListener('DOMContentLoaded', function() {
    const askForm = document.getElementById('askForm');
    if (askForm) {
        askForm.addEventListener('submit', function(e) {
            e.preventDefault();
            const question = document.getElementById('question').value;
            const responseArea = document.getElementById('responseArea');
            responseArea.innerHTML = '<div class="spinner-border spinner-border-sm" role="status"></div> Thinking...';
            fetch('/ask', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/x-www-form-urlencoded',
                },
                body: new URLSearchParams({'question': question})
            })
            .then(response => response.json())
            .then(data => {
                responseArea.innerHTML = '<div class="alert alert-info">' + data.response + '</div>';
            })
            .catch(error => {
                responseArea.innerHTML = '<div class="alert alert-danger">Error: ' + error + '</div>';
            });
        });
    }
});

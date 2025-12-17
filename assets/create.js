CTFd.plugin.run((_CTFd) => {
    const $ = _CTFd.lib.$;
    
    if (typeof CTFd.translations === 'undefined') {
        CTFd.translations = {};
    }
    const __ = (str) => CTFd.translations[str] || str;

    // Ensure challenge type is set correctly
    $('#chaltype').val('golfholechallenge');
    
    // The form submission is completely overridden by this script.
    // We use a flag to prevent re-binding and multiple submissions.
    const form = $('form[action="/admin/challenges/new"], form[x-action="create_challenge"]');
    
    if (form.data('multi-question-bound')) {
        console.log("Multi Question Challenge create script already bound, skipping.");
        return;
    }
    form.data('multi-question-bound', true);

    // Detach all existing submit handlers to prevent duplicate submissions
    form.off('submit');

    form.on('submit', function(e) {
        e.preventDefault();
        e.stopImmediatePropagation();

        const submitButton = $('.create-challenge-submit');
        submitButton.prop('disabled', true);
        
        // Validate required fields
        const name = $('input[name="name"]').val();
        const category = $('input[name="category"]').val();
        const description = $('textarea[name="description"]').val();
        
        if (!name || !category) {
            alert(__('Please fill out the challenge name and category'));
            return;
        }
        
        // Validate par for golf hole challenges
        const par = $('input[name="par"]').val();
        if (typeof par === 'undefined' || par === null || par === '') {
            alert(__('Please specify a par for the golf hole (integer)'));
            return;
        }
        if (!/^[-+]?[0-9]+$/.test(par)) {
            alert(__('Par must be an integer'));
            return;
        }
        
        // Collect all form data into a JSON object
        const data = {};
        const formData = new FormData(this);
        for (const [key, value] of formData.entries()) {
            data[key] = value;
        }

    // Ensure the challenge type is set correctly and send par as integer
    data['type'] = 'golfholechallenge';
    // Prefer the explicit input value for par as integer
    data['par'] = parseInt($('input[name="par"]').val(), 10);
        
        // Use CTFd.fetch to submit to the correct API endpoint
        _CTFd.fetch('/api/v1/challenges', {
            method: 'POST',
            body: JSON.stringify(data),
            headers: {
                'Content-Type': 'application/json',
                'Accept': 'application/json'
            }
        })
        .then(response => {
            if (response.ok) {
                return response.json();
            } else {
                // Handle non-ok responses
                return response.json().then(err => { throw err; });
            }
        })
        .then(response => {
            if (response.success) {
                // Redirect to challenges page on success
                window.location.href = '/admin/challenges';
            } else {
                console.error('Create failed:', response);
                let error_message = __('Failed to create challenge. Please check all fields are filled correctly.');
                if (response.errors) {
                    error_message = Object.values(response.errors).join('\n');
                }
                alert(error_message);
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert(__('An error occurred while creating the challenge'));
        })
        .finally(() => {
            submitButton.prop('disabled', false); // Re-enable button
        });
    });
    
    // We no longer need a separate click handler for the button,
    // as the form's submit event is now the single source of truth.
    $('.create-challenge-submit').off('click');
    
    console.log("Multi Question Challenge create script loaded and form submission overridden.");
}); 
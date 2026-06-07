document.addEventListener('DOMContentLoaded', function () {
    const productTypeField = document.getElementById('id_product_type');
    const sizeOptionField = document.getElementById('id_size_option');

    // Update size option choices based on product type selection
    productTypeField.addEventListener('change', function () {
        const selectedType = this.value;

        // Define your size options based on product type
        const sizeOptions = {
            'clothing': [
                ['S', 'S'],
                ['M', 'M'],
                ['L', 'L'],
                ['XL', 'XL'],
                ['XXL', 'XXL'],
                ['One Size', 'One Size'],
                ['Adjustable', 'Adjustable'],
            ],
            'bag': [
                ['Mini', 'Mini'],
                ['Small', 'Small'],
                ['Medium', 'Medium'],
                ['Large', 'Large'],
                ['Oversized', 'Oversized'],
            ],
            'accessory': [['One Size', 'One Size']],
            'jewelry': [
                ['5', '5'],
                ['6', '6'],
                ['7', '7'],
                ['8', '8'],
                ['9', '9'],
                ['10', '10'],
                ['11', '11'],
                ['12', '12'],
            ],
        };

        // Clear existing options
        sizeOptionField.innerHTML = '';

        // Populate the size options based on the selected type
        const options = sizeOptions[selectedType] || [];
        options.forEach(function (option) {
            const newOption = document.createElement('option');
            newOption.value = option[0];
            newOption.text = option[1];
            sizeOptionField.appendChild(newOption);
        });
    });
});

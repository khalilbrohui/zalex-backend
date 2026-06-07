document.addEventListener('DOMContentLoaded', function () {
    const productTypeSelect = document.querySelector('select[name="product_type"]');
    const sizeOptionsSelect = document.querySelector('select[name="size_options"]');

    function updateSizeOptions() {
        const selectedType = productTypeSelect.value;
        const options = {
            clothing: [
                { value: "S", text: "S" },
                { value: "M", text: "M" },
                { value: "L", text: "L" },
                { value: "XL", text: "XL" },
                { value: "XXL", text: "XXL" },
                { value: "One Size", text: "One Size" },
                { value: "Adjustable", text: "Adjustable" },
            ],
            bag: [
                { value: "Mini", text: "Mini" },
                { value: "Small", text: "Small" },
                { value: "Medium", text: "Medium" },
                { value: "Large", text: "Large" },
                { value: "Oversized", text: "Oversized" },
            ],
            accessory: [
                { value: "One Size", text: "One Size" },
            ],
            jewelry: [
                { value: "5", text: "Size 5" },
                { value: "6", text: "Size 6" },
                { value: "7", text: "Size 7" },
                { value: "8", text: "Size 8" },
                { value: "9", text: "Size 9" },
                { value: "10", text: "Size 10" },
                { value: "11", text: "Size 11" },
                { value: "12", text: "Size 12" },
            ],
        };

        // Clear current size options
        sizeOptionsSelect.innerHTML = '';

        // Add the new options based on product type
        options[selectedType].forEach(option => {
            const newOption = document.createElement('option');
            newOption.value = option.value;
            newOption.textContent = option.text;
            sizeOptionsSelect.appendChild(newOption);
        });
    }

    if (productTypeSelect) {
        productTypeSelect.addEventListener('change', updateSizeOptions);
        updateSizeOptions(); // Call on page load to set initial options
    }
});

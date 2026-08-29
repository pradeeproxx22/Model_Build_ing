const promptInput = document.getElementById("prompt");
const generateButton = document.getElementById("generateBtn");
const resultDiv = document.getElementById("result");

// tap/click ripple feedback
generateButton.addEventListener("click", function () {
    generateButton.classList.remove("ripple");
    void generateButton.offsetWidth;
    generateButton.classList.add("ripple");
});

generateButton.addEventListener("click", async function () {

    const prompt = promptInput.value.trim();

    if (prompt === "") {
        showError("Please enter a prompt.");
        return;
    }

    // clear any previous image/error before starting a new request
    resultDiv.innerHTML = "";

    generateButton.disabled = true;
    generateButton.querySelector(".btn-label").textContent = "Generating...";

    try {

        const response = await fetch("/api/generate", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                prompt: prompt
            })
        });

        const data = await response.json();

        if (!data.success) {
            showError(data.error);
            return;
        }

        const image = document.createElement("img");
        image.src = "data:image/png;base64," + data.image;
        image.className = "generated-image";

        resultDiv.innerHTML = "";
        resultDiv.appendChild(image);

    } catch (error) {

        console.error(error);
        showError("Could not reach the server. Please check your connection and try again.");

    } finally {

        generateButton.disabled = false;
        generateButton.querySelector(".btn-label").textContent = "Generate Image";
    }
});

function showError(message) {
    resultDiv.innerHTML = "";

    const errorBox = document.createElement("div");
    errorBox.className = "error-banner";
    errorBox.textContent = message;

    resultDiv.appendChild(errorBox);
}
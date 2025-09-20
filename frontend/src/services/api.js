// The base URL of our Flask API
const API_URL = 'http://127.0.0.1:5000/api';

/**
 * Fetches all donors from the backend API.
 * @returns {Promise<Array>} A promise that resolves to an array of donor objects.
 */
export const getDonors = async () => {
    try {
        const response = await fetch(`${API_URL}/donors`);
        if (!response.ok) {
            throw new Error('Network response was not ok');
        }
        const data = await response.json();
        return data;
    } catch (error) {
        console.error("Failed to fetch donors:", error);
        return []; // Return an empty array on error
    }
};
/**
 * Finds compatible recipients for a given donor ID.
 * @param {string} donorId The ID of the donor.
 * @returns {Promise<Array>} A promise that resolves to an array of recipient objects.
 */
export const findMatchesForDonor = async (donorId) => {
    try {
        const response = await fetch(`${API_URL}/donors/${donorId}/matches`);
        if (!response.ok) {
            throw new Error('Network response was not ok');
        }
        const data = await response.json();
        return data;
    } catch (error) {
        console.error(`Failed to fetch matches for donor ${donorId}:`, error);
        return [];
    }
};
/**
 * Adds a new donor to the database.
 * @param {object} donorData The data for the new donor.
 * @returns {Promise<object>} A promise that resolves to the new donor object.
 */
export const addDonor = async (donorData) => {
    try {
        const response = await fetch(`${API_URL}/start_allocation`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(donorData),
        });
        if (!response.ok) {
            throw new Error('Network response was not ok');
        }
        return await response.json();
    } catch (error) {
        console.error("Failed to add donor:", error);
        throw error;
    }
};

/**
 * Adds a new recipient to the database.
 * @param {object} recipientData The data for the new recipient.
 * @returns {Promise<object>} A promise that resolves to the new recipient object.
 */
export const addRecipient = async (recipientData) => {
    try {
        const response = await fetch(`${API_URL}/recipients`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(recipientData),
        });
        if (!response.ok) {
            throw new Error('Network response was not ok');
        }
        return await response.json();
    } catch (error) {
        console.error("Failed to add recipient:", error);
        throw error;
    }
};
/**
 * Calculates the travel route between two hospitals.
 * @param {string} originHospitalId The starting hospital ID.
 * @param {string} destinationHospitalId The destination hospital ID.
 * @returns {Promise<object>} A promise that resolves to the route info.
 */
export const calculateRoute = async (originHospitalId, destinationHospitalId) => {
    try {
        const response = await fetch(`${API_URL}/logistics/calculate_route`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                origin_hospital_id: originHospitalId,
                destination_hospital_id: destinationHospitalId,
            }),
        });
        if (!response.ok) {
            throw new Error('Network response was not ok');
        }
        return await response.json();
    } catch (error) {
        console.error("Failed to calculate route:", error);
        return { error: "Calculation failed" };
    }
};
export const getOptions = async (optionType) => {
    try {
        const response = await fetch(`${API_URL}/options/${optionType}`);
        if (!response.ok) {
            throw new Error('Network response was not ok');
        }
        return await response.json();
    } catch (error) {
        console.error(`Failed to fetch options for ${optionType}:`, error);
        return [];
    }
};
/**
 * Sends a question to the AI assistant.
 * @param {string} question The user's question.
 * @returns {Promise<object>} A promise that resolves to the assistant's answer.
 */
export const askAssistant = async (question) => {
    try {
        const response = await fetch(`${API_URL}/assistant/query`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ question }),
        });
        if (!response.ok) {
            throw new Error('Network response was not ok');
        }
        return await response.json();
    } catch (error) {
        console.error("Failed to query assistant:", error);
        return { answer: "Sorry, I couldn't connect to the assistant." };
    }
};
// We will add more functions here later (e.g., addDonor, findMatches, etc.)
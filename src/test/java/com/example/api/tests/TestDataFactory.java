package com.example.api.tests;

import com.github.javafaker.Faker;
import org.json.JSONObject;
import org.json.JSONArray;
import java.util.Random;

public class TestDataFactory {
    
    private final Faker faker;
    private final Random random;
    
    public TestDataFactory() {
        this.faker = new Faker();
        this.random = new Random();
    }
    
    // User methods
    public JSONObject createValidUser() {
        JSONObject user = new JSONObject();
        user.put("id", random.nextInt(10000));
        user.put("username", faker.name().username());
        user.put("firstName", faker.name().firstName());
        user.put("lastName", faker.name().lastName());
        user.put("email", faker.internet().emailAddress());
        user.put("password", "password123");
        user.put("phone", faker.phoneNumber().phoneNumber());
        user.put("userStatus", 1);
        return user;
    }
    
    public JSONObject createUserRequest() {
        return createValidUser();
    }
    
    public JSONArray getUsersList() {
        JSONArray users = new JSONArray();
        for (int i = 0; i < 3; i++) {
            users.put(createValidUser());
        }
        return users;
    }
    
    public JSONArray createUserArray(int count) {
        JSONArray users = new JSONArray();
        for (int i = 0; i < count; i++) {
            users.put(createValidUser());
        }
        return users;
    }
    
    public void setInvalidUserList() {
        // Method for invalid user list setup
    }
    
    public JSONObject getUser() {
        return createValidUser();
    }
    
    public String[] getUsernames() {
        return new String[]{"user1", "user2", "testuser"};
    }
    
    public String getValidAuthToken() {
        return "valid-token-123";
    }
    
    public String getInvalidAuthToken() {
        return "invalid-token";
    }
    
    // Pet methods
    public JSONObject createValidPet() {
        JSONObject pet = new JSONObject();
        pet.put("id", random.nextInt(10000));
        pet.put("name", faker.cat().name());
        pet.put("status", "available");
        
        JSONObject category = new JSONObject();
        category.put("id", random.nextInt(100));
        category.put("name", faker.animal().name());
        pet.put("category", category);
        
        JSONArray photoUrls = new JSONArray();
        photoUrls.put("https://example.com/photo1.jpg");
        pet.put("photoUrls", photoUrls);
        
        return pet;
    }
    
    public JSONObject createInvalidPet() {
        JSONObject pet = new JSONObject();
        pet.put("id", -1); // Invalid ID
        pet.put("name", ""); // Empty name
        return pet;
    }
    
    public JSONObject createPetWithoutName() {
        JSONObject pet = new JSONObject();
        pet.put("id", random.nextInt(10000));
        pet.put("status", "available");
        // No name field
        return pet;
    }
    
    public JSONObject createPet() {
        return createValidPet();
    }
    
    public long getRandomPetId() {
        return random.nextInt(1000) + 1;
    }
    
    public long getRandomNonExistentPetId() {
        return 999999;
    }
    
    public String getRandomPetStatus() {
        String[] statuses = {"available", "pending", "sold"};
        return statuses[random.nextInt(statuses.length)];
    }
    
    public String[] getTags() {
        return new String[]{"tag1", "tag2", "friendly"};
    }
    
    public int getExpectedPetCount() {
        return 10; // Expected count for tests
    }
    
    public long getPetId() {
        return getRandomPetId();
    }
    
    public String getImagePath() {
        return "test-image.jpg";
    }
    
    // Order methods
    public JSONObject createValidOrder() {
        JSONObject order = new JSONObject();
        order.put("id", random.nextInt(10000));
        order.put("petId", getRandomPetId());
        order.put("quantity", random.nextInt(5) + 1);
        order.put("shipDate", "2024-12-10T10:00:00.000Z");
        order.put("status", "placed");
        order.put("complete", false);
        return order;
    }
    
    public JSONObject validOrderRequest() {
        return createValidOrder();
    }
    
    public JSONObject invalidOrderRequest() {
        JSONObject order = new JSONObject();
        order.put("id", -1); // Invalid ID
        order.put("quantity", -5); // Invalid quantity
        return order;
    }
    
    public JSONObject missingOrderRequest() {
        JSONObject order = new JSONObject();
        // Missing required fields
        return order;
    }
    
    public long getValidOrderId() {
        return random.nextInt(1000) + 1;
    }
    
    // Utility methods
    public String getInvalidToken() {
        return "invalid-api-key";
    }
    
    public String generateRandomString(int length) {
        String chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789";
        StringBuilder result = new StringBuilder();
        for (int i = 0; i < length; i++) {
            result.append(chars.charAt(random.nextInt(chars.length())));
        }
        return result.toString();
    }
    
    public String generateRandomEmail() {
        return generateRandomString(8) + "@test.com";
    }
}
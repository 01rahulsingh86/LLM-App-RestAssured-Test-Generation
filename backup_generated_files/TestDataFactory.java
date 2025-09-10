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
    
    public JSONObject createValidApiResponse() {
        return new JSONObject({
  "code": 1,
  "type": "test_type",
  "message": "test_message"
});
    }
    
    public JSONObject createValidCategory() {
        return new JSONObject({
  "id": 1,
  "name": "test_name"
});
    }
    
    public JSONObject createValidPet() {
        return new JSONObject({
  "id": 1,
  "category": "test_category",
  "name": "test_name",
  "photoUrls": [
    "item1"
  ],
  "tags": [
    "item1"
  ],
  "status": "available"
});
    }
    
    public JSONObject createValidTag() {
        return new JSONObject({
  "id": 1,
  "name": "test_name"
});
    }
    
    public JSONObject createValidOrder() {
        return new JSONObject({
  "id": 1,
  "petId": 1,
  "quantity": 1,
  "shipDate": "test_shipDate",
  "status": "placed",
  "complete": true
});
    }
    
    public JSONObject createValidUser() {
        return new JSONObject({
  "id": 1,
  "username": "test_username",
  "firstName": "test_firstName",
  "lastName": "test_lastName",
  "email": "test@example.com",
  "password": "test_password",
  "phone": "test_phone",
  "userStatus": 1
});
    }
    
}

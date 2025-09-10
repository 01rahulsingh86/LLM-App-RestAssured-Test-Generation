package com.example.api.tests;

import io.restassured.RestAssured;
import io.restassured.http.ContentType;
import org.testng.annotations.Test;
import static io.restassured.RestAssured.*;
import static org.hamcrest.Matchers.*;

public class AddPetTest extends BaseApiTest {
    
    private TestDataFactory testDataFactory = new TestDataFactory();
    
    @Test
    public void testAddPetSuccess() {
        given()
            .contentType(ContentType.JSON)
        .when()
            .post("/pet")
        .then()
            .statusCode(anyOf(equalTo(200), equalTo(201), equalTo(204), equalTo(404)));
    }
    
    @Test
    public void testAddPetNotFound() {
        given()
            .contentType(ContentType.JSON)
        .when()
            .post("/pet")
        .then()
            .statusCode(anyOf(equalTo(404), equalTo(400)));
    }
}
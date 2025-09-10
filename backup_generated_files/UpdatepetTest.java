package com.example.api.tests;

import io.restassured.RestAssured;
import io.restassured.http.ContentType;
import org.testng.annotations.Test;
import static io.restassured.RestAssured.*;
import static org.hamcrest.Matchers.*;

/**
 * Generated test class for PUT /pet
 * Based on Swagger/OpenAPI specification
 */
public class UpdatepetTest extends BaseApiTest {
    
    private TestDataFactory testDataFactory = new TestDataFactory();
    
    @Test
    public void testUpdatepetSuccess() {
        given()
            .contentType(ContentType.JSON)
            .body(testDataFactory.createValidPet().toString())
        .when()
            .put("/pet")
        .then()
            .statusCode(anyOf(equalTo(200)));
    }

    @Test
    public void testUpdatepetBadRequest() {
        given()
            .contentType(ContentType.JSON)
            .body("{}")  // Empty/invalid body
        .when()
            .put("/pet")
        .then()
            .statusCode(400);
    }

    @Test
    public void testUpdatepetMethodNotAllowed() {
        given()
        .when()
            .get("/pet")
        .then()
            .statusCode(405);
    }
}

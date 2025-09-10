package com.example.api.tests;

import io.restassured.RestAssured;
import io.restassured.http.ContentType;
import org.testng.annotations.Test;
import static io.restassured.RestAssured.*;
import static org.hamcrest.Matchers.*;

/**
 * Generated test class for POST /pet
 * Based on Swagger/OpenAPI specification
 */
public class AddpetTest extends BaseApiTest {
    
    private TestDataFactory testDataFactory = new TestDataFactory();
    
    @Test
    public void testAddpetSuccess() {
        given()
            .contentType(ContentType.JSON)
            .body(testDataFactory.createValidPet().toString())
        .when()
            .post("/pet")
        .then()
            .statusCode(anyOf(equalTo(200)));
    }

    @Test
    public void testAddpetMethodNotAllowed() {
        given()
        .when()
            .get("/pet")
        .then()
            .statusCode(405);
    }
}

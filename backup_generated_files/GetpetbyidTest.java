package com.example.api.tests;

import io.restassured.RestAssured;
import io.restassured.http.ContentType;
import org.testng.annotations.Test;
import static io.restassured.RestAssured.*;
import static org.hamcrest.Matchers.*;

/**
 * Generated test class for GET /pet/{petId}
 * Based on Swagger/OpenAPI specification
 */
public class GetpetbyidTest extends BaseApiTest {
    
    private TestDataFactory testDataFactory = new TestDataFactory();
    
    @Test
    public void testGetpetbyidSuccess() {
        given()
        .when()
            .get("/pet/1")
        .then()
            .statusCode(anyOf(equalTo(200)));
    }

    @Test
    public void testGetpetbyidBadRequest() {
        given()
        .when()
            .get("/pet/1")
        .then()
            .statusCode(400);
    }

    @Test
    public void testGetpetbyidNotFound() {
        given()
        .when()
            .get("/pet/999999")
        .then()
            .statusCode(404);
    }

    @Test
    public void testGetpetbyidMethodNotAllowed() {
        given()
        .when()
            .post("/pet/1")
        .then()
            .statusCode(405);
    }
}

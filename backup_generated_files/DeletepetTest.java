package com.example.api.tests;

import io.restassured.RestAssured;
import io.restassured.http.ContentType;
import org.testng.annotations.Test;
import static io.restassured.RestAssured.*;
import static org.hamcrest.Matchers.*;

/**
 * Generated test class for DELETE /pet/{petId}
 * Based on Swagger/OpenAPI specification
 */
public class DeletepetTest extends BaseApiTest {
    
    private TestDataFactory testDataFactory = new TestDataFactory();
    
    @Test
    public void testDeletepetSuccess() {
        given()
        .when()
            .delete("/pet/1")
        .then()
            .statusCode(anyOf(equalTo(200)));
    }

    @Test
    public void testDeletepetBadRequest() {
        given()
        .when()
            .delete("/pet/1")
        .then()
            .statusCode(400);
    }

    @Test
    public void testDeletepetNotFound() {
        given()
        .when()
            .delete("/pet/999999")
        .then()
            .statusCode(404);
    }

    @Test
    public void testDeletepetMethodNotAllowed() {
        given()
        .when()
            .get("/pet/1")
        .then()
            .statusCode(405);
    }
}

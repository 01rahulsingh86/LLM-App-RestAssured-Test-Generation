package com.example.api.tests;

import io.restassured.RestAssured;
import io.restassured.http.ContentType;
import org.testng.annotations.Test;
import static io.restassured.RestAssured.*;
import static org.hamcrest.Matchers.*;

/**
 * Generated test class for DELETE /user/{username}
 * Based on Swagger/OpenAPI specification
 */
public class DeleteuserTest extends BaseApiTest {
    
    private TestDataFactory testDataFactory = new TestDataFactory();
    
    @Test
    public void testDeleteuserSuccess() {
        given()
        .when()
            .delete("/user/testuser")
        .then()
            .statusCode(anyOf(equalTo(200)));
    }

    @Test
    public void testDeleteuserBadRequest() {
        given()
        .when()
            .delete("/user/testuser")
        .then()
            .statusCode(400);
    }

    @Test
    public void testDeleteuserNotFound() {
        given()
        .when()
            .delete("/user/nonexistentuser")
        .then()
            .statusCode(404);
    }

    @Test
    public void testDeleteuserMethodNotAllowed() {
        given()
        .when()
            .get("/user/testuser")
        .then()
            .statusCode(405);
    }
}

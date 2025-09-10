package com.example.api.tests;

import io.restassured.RestAssured;
import io.restassured.http.ContentType;
import org.testng.annotations.Test;
import static io.restassured.RestAssured.*;
import static org.hamcrest.Matchers.*;

/**
 * Generated test class for GET /user/login
 * Based on Swagger/OpenAPI specification
 */
public class LoginuserTest extends BaseApiTest {
    
    private TestDataFactory testDataFactory = new TestDataFactory();
    
    @Test
    public void testLoginuserSuccess() {
        given()
            .queryParam("username", "test_value")
            .queryParam("password", "test_value")
        .when()
            .get("/user/login")
        .then()
            .statusCode(anyOf(equalTo(200)));
    }

    @Test
    public void testLoginuserBadRequest() {
        given()
            .queryParam("username", "")
            .queryParam("password", "")
        .when()
            .get("/user/login")
        .then()
            .statusCode(400);
    }

    @Test
    public void testLoginuserMethodNotAllowed() {
        given()
        .when()
            .post("/user/login")
        .then()
            .statusCode(405);
    }
}

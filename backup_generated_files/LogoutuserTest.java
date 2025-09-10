package com.example.api.tests;

import io.restassured.RestAssured;
import io.restassured.http.ContentType;
import org.testng.annotations.Test;
import static io.restassured.RestAssured.*;
import static org.hamcrest.Matchers.*;

/**
 * Generated test class for GET /user/logout
 * Based on Swagger/OpenAPI specification
 */
public class LogoutuserTest extends BaseApiTest {
    
    private TestDataFactory testDataFactory = new TestDataFactory();
    
    @Test
    public void testLogoutuserSuccess() {
        given()
        .when()
            .get("/user/logout")
        .then()
            .statusCode(anyOf(equalTo(200)));
    }

    @Test
    public void testLogoutuserMethodNotAllowed() {
        given()
        .when()
            .post("/user/logout")
        .then()
            .statusCode(405);
    }
}

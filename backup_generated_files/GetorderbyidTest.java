package com.example.api.tests;

import io.restassured.RestAssured;
import io.restassured.http.ContentType;
import org.testng.annotations.Test;
import static io.restassured.RestAssured.*;
import static org.hamcrest.Matchers.*;

/**
 * Generated test class for GET /store/order/{orderId}
 * Based on Swagger/OpenAPI specification
 */
public class GetorderbyidTest extends BaseApiTest {
    
    private TestDataFactory testDataFactory = new TestDataFactory();
    
    @Test
    public void testGetorderbyidSuccess() {
        given()
        .when()
            .get("/store/order/1")
        .then()
            .statusCode(anyOf(equalTo(200)));
    }

    @Test
    public void testGetorderbyidBadRequest() {
        given()
        .when()
            .get("/store/order/1")
        .then()
            .statusCode(400);
    }

    @Test
    public void testGetorderbyidNotFound() {
        given()
        .when()
            .get("/store/order/999999")
        .then()
            .statusCode(404);
    }

    @Test
    public void testGetorderbyidMethodNotAllowed() {
        given()
        .when()
            .post("/store/order/1")
        .then()
            .statusCode(405);
    }
}

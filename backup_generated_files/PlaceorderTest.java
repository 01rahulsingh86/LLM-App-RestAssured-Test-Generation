package com.example.api.tests;

import io.restassured.RestAssured;
import io.restassured.http.ContentType;
import org.testng.annotations.Test;
import static io.restassured.RestAssured.*;
import static org.hamcrest.Matchers.*;

/**
 * Generated test class for POST /store/order
 * Based on Swagger/OpenAPI specification
 */
public class PlaceorderTest extends BaseApiTest {
    
    private TestDataFactory testDataFactory = new TestDataFactory();
    
    @Test
    public void testPlaceorderSuccess() {
        given()
            .contentType(ContentType.JSON)
            .body(testDataFactory.createValidOrder().toString())
        .when()
            .post("/store/order")
        .then()
            .statusCode(anyOf(equalTo(200)));
    }

    @Test
    public void testPlaceorderBadRequest() {
        given()
            .contentType(ContentType.JSON)
            .body("{}")  // Empty/invalid body
        .when()
            .post("/store/order")
        .then()
            .statusCode(400);
    }

    @Test
    public void testPlaceorderMethodNotAllowed() {
        given()
        .when()
            .get("/store/order")
        .then()
            .statusCode(405);
    }
}

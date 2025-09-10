package com.example.api.tests;

import io.restassured.RestAssured;
import io.restassured.http.ContentType;
import org.testng.annotations.Test;
import static io.restassured.RestAssured.*;
import static org.hamcrest.Matchers.*;

/**
 * Generated test class for GET /pet/findByStatus
 * Based on Swagger/OpenAPI specification
 */
public class FindpetsbystatusTest extends BaseApiTest {
    
    private TestDataFactory testDataFactory = new TestDataFactory();
    
    @Test
    public void testFindpetsbystatusSuccess() {
        given()
        .when()
            .get("/pet/findByStatus")
        .then()
            .statusCode(anyOf(equalTo(200)));
    }

    @Test
    public void testFindpetsbystatusBadRequest() {
        given()
        .when()
            .get("/pet/findByStatus")
        .then()
            .statusCode(400);
    }

    @Test
    public void testFindpetsbystatusMethodNotAllowed() {
        given()
        .when()
            .post("/pet/findByStatus")
        .then()
            .statusCode(405);
    }
}
